"""Durable exclusive ownership of an overlapping physical work area.

No timed release: an interrupted operation may leave an arm in occupied space.
The owner must be observed at its commissioned parking pose before release.
"""
import fcntl
import json
import math
import os
from pathlib import Path
import time
from contextlib import contextmanager

CONFIG = Path('/etc/armfarm-server/shared-areas.json')
STATE = Path('/var/lib/armfarm-server/pens/shared-areas')


def configuration():
    if not CONFIG.exists():
        return {}
    return json.loads(CONFIG.read_text())['areas']


def area_for(arm, areas=None):
    matches = [(name, value) for name, value in (configuration() if areas is None else areas).items()
               if arm in value['arms']]
    if len(matches) > 1:
        raise ValueError('Arm belongs to multiple shared areas')
    return matches[0] if matches else None


def parking_error(preflight, now=None):
    ready = preflight.get('sorting_readiness') or {}
    if ready.get('physical_validated') is not True:
        return 'Physical acceptance is incomplete'
    target = ready.get('parking_joints_deg') or {}
    required = ('shoulder_pan', 'shoulder_lift', 'elbow_flex', 'wrist_flex', 'wrist_roll')
    if set(target) != set(required):
        return 'Verified five-joint parking pose is missing'
    if any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in target.values()):
        return 'Invalid parking target'
    latest = (preflight.get('recording') or {}).get('latest') or {}
    now = time.time() if now is None else now
    if not 0 <= now - latest.get('t_wall', 0) <= 2:
        return 'Parking feedback is stale'
    if latest.get('fault_bits') != [0] * 6 or latest.get('missing_ids'):
        return 'Motor feedback contains faults or missing motors'
    if latest.get('torque') != [1] * 6 or latest.get('mode') != [0] * 6:
        return 'Parking requires enabled position control on every motor'
    velocity = latest.get('velocity_raw', [])
    raw = latest.get('state_raw', [])
    if (len(velocity) != 6 or len(raw) != 6 or
            any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in [*velocity, *raw])):
        return 'Invalid motor sample'
    if any(abs(v) > 5 for v in velocity):
        return 'Arm is still moving'
    try:
        cal = latest['calibration']
        for joint, goal in target.items():
            c = cal[joint]
            actual = (latest['state_raw'][c['id'] - 1] - (c['range_min'] + c['range_max']) / 2) * 360 / 4095
            if abs(actual - goal) > 3:
                return joint + ': arm has not returned to its parking pose'
        c = cal['gripper']
        opening = (latest['state_raw'][c['id'] - 1] - c['range_min']) * 100 / (c['range_max'] - c['range_min'])
        if abs(opening - ready['parking_gripper_percent']) > 5:
            return 'Gripper is not at its verified empty parking opening'
    except (KeyError, TypeError, IndexError, ZeroDivisionError):
        return 'Parking feedback is incomplete'
    return None


class SharedArea:
    def __init__(self, remote, *, root=STATE, areas=None):
        self.remote = remote
        self.root = Path(root)
        self.areas = areas

    @contextmanager
    def locked(self, name):
        if not name or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-_' for c in name):
            raise ValueError('Invalid shared-area name')
        self.root.mkdir(parents=True, exist_ok=True)
        with (self.root / (name + '.lock')).open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield self.root / (name + '.json')

    @staticmethod
    def read(path):
        return json.loads(path.read_text()) if path.exists() else {'owner': None}

    @staticmethod
    def write(path, value):
        pending = path.with_suffix('.pending')
        with pending.open('w') as stream:
            json.dump(value, stream)
            stream.flush()
            os.fsync(stream.fileno())
        pending.replace(path)
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def acquire(self, run, agent, arm):
        area = area_for(arm, self.areas)
        if area is None:
            return True
        name, config = area
        owner = {'run': str(run), 'agent': str(agent), 'arm': arm}
        with self.locked(name) as path:
            state = self.read(path)
            if state['owner'] == owner:
                return True
            if state['owner'] is not None:
                return False
            for peer in config['arms']:
                error = parking_error(self.remote(peer, {'action': 'preflight'}, timeout=12))
                if error:
                    raise PermissionError(peer + ': shared area unavailable: ' + error)
            self.write(path, {'owner': owner, 'acquired_at': time.time(), 'area': name})
            return True

    def release(self, run, agent, arm, recipient=None):
        area = area_for(arm, self.areas)
        if area is None:
            return
        name, _ = area
        owner = {'run': str(run), 'agent': str(agent), 'arm': arm}
        with self.locked(name) as path:
            state = self.read(path)
            if state['owner'] != owner:
                raise PermissionError('Only the shared-area owner may release it')
            error = parking_error(self.remote(arm, {'action': 'preflight'}, timeout=12))
            if error:
                raise PermissionError('Shared-area ownership retained: ' + error)
            new_owner = dict(owner, agent=str(recipient)) if recipient else None
            self.write(path, {'owner': new_owner, 'released_at': time.time(), 'previous_owner': owner, 'area': name})

    def snapshot(self):
        result = {}
        for name in (configuration() if self.areas is None else self.areas):
            with self.locked(name) as path:
                result[name] = self.read(path)
        return result
