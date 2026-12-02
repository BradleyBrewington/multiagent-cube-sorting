import copy
import json
import subprocess
import threading
import time
from collections import deque
from pathlib import Path
from .io import bookings, get, get_json, ReadError


class Collector:
    def __init__(self, config):
        self.config = config
        self.lock = threading.RLock()
        self.sources = {}
        self.frames = {}
        self.sequences = {}
        self.jobs = {}
        self.closed = threading.Event()
        self.threads = []
        self.events = deque(maxlen=100)
        self.started = time.time()
        self.aliases = {}
        self.state_file = Path(config.get('state_file', '/var/lib/armfarm-ops/labels.json'))
        self.audit = deque(maxlen=200)
        if self.state_file.exists():
            saved = json.loads(self.state_file.read_text())
            self.aliases = saved.get('labels', {})
            self.audit.extend(saved.get('audit', [])[-200:])

    def add(self, key, reader, interval=5):
        self.jobs[key] = (reader, interval)

    def record(self, key, data=None, error=None, now=None):
        now = time.time() if now is None else now
        with self.lock:
            if error is None and key in ('overhead', 'onboard', 'car-A', 'car-B'):
                data = copy.deepcopy(data)
                rows = data.items() if key == 'onboard' else [('camera', data.get('camera', {}))] if key.startswith('car-') else [('camera', data)]
                for role, row in rows:
                    if not isinstance(row, dict):
                        continue
                    sequence = row.get('frame_sequence', row.get('frames'))
                    if sequence is None:
                        continue
                    identity = (row.get('camera_session'), sequence)
                    previous, changed = self.sequences.get((key, role), (None, now))
                    changed = now if identity != previous else changed
                    self.sequences[(key, role)] = (identity, changed)
                    row['_ops_stalled'] = now - changed > 12
            old = self.sources.get(key, {})
            if key == 'services' and error is None and isinstance(old.get('data'), list):
                prior = {row.get('Id'): row for row in old['data']}
                for row in data:
                    previous = prior.get(row.get('Id'))
                    if previous and row.get('MainPID') != previous.get('MainPID'):
                        self.events.appendleft({'at': now, 'source': row.get('Id'), 'message': 'Service process changed'})
            self.sources[key] = {'data': data if error is None else old.get('data'),
                                 'success': now if error is None else old.get('success'),
                                 'attempt': now, 'error': error}
            if bool(old.get('error')) != bool(error):
                self.events.appendleft({'at': now, 'source': key, 'message': 'Not reporting' if error else 'Reporting again'})

    def poll(self, key):
        try:
            self.record(key, self.jobs[key][0]())
        except Exception as error:
            # Exception strings may contain private endpoints or credentials.
            self.record(key, error=type(error).__name__)

    def start(self):
        for key, (_, interval) in self.jobs.items():
            def run(key=key, interval=interval):
                while not self.closed.is_set():
                    self.poll(key)
                    self.closed.wait(interval)
            thread = threading.Thread(target=run, name='ops-' + key, daemon=True)
            thread.start()
            self.threads.append(thread)

    def stop(self):
        self.closed.set()

    def snapshot(self):
        with self.lock:
            return copy.deepcopy(self.sources), copy.deepcopy(self.aliases), list(self.events)

    def label(self, identity, label, actor):
        import re
        if not isinstance(identity, str) or not re.fullmatch('[a-f0-9]{32}', identity):
            raise ValueError('Invalid guest identity')
        if not isinstance(label, str) or len(label.strip()) > 80 or any(ord(c) < 32 for c in label):
            raise ValueError('Use a name of at most 80 characters')
        with self.lock:
            sources = self.sources.values()
            known = any(isinstance(s.get('data'), dict) and any(r.get('owner') == identity for r in s['data'].get('sessions', [])) for s in sources)
            if not known and identity not in self.aliases:
                raise ValueError('Guest is not in the observed reservations')
            next_labels = dict(self.aliases)
            if label.strip():
                next_labels[identity] = label.strip()
            else:
                next_labels.pop(identity, None)
            event = {'at': time.time(), 'actor': actor, 'identity': identity, 'label': label.strip()}
            audit = [*self.audit, event][-200:]
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            temp = self.state_file.with_suffix('.tmp')
            temp.write_text(json.dumps({'labels': next_labels, 'audit': audit}), encoding='utf-8')
            temp.replace(self.state_file)
            self.aliases = next_labels
            self.audit.append(event)

    def jpeg(self, key, url, age_header='x-frame-age-ms', divisor=1000):
        began = time.time()
        data, headers = get(url, timeout=2, limit=2 * 1024 * 1024)
        if not data.startswith(b'\xff\xd8'):
            raise ReadError('Invalid image')
        age = None
        try:
            if age_header == 'x-crew-camera':
                age = float(json.loads(headers[age_header])['receive_age_seconds'])
            elif age_header:
                age = float(headers[age_header]) / divisor
        except (KeyError, ValueError, TypeError):
            pass
        if age is not None and (age < 0 or age > 5):
            raise ReadError('Stale image')
        with self.lock:
            self.frames[key] = {'data': data, 'received': time.time(), 'captured': began - age if age is not None else None}
        return {'age': age, 'received': time.time()}


def configured(config):
    c = Collector(config)
    for kind, path in config['databases'].items():
        c.add('booking-' + kind, lambda p=path, a=kind == 'arms': bookings(p, a))
    for kind, file in config['bridge_configs'].items():
        cfg = json.loads(Path(file).read_text())['runtime']
        base, headers = cfg['url'], {'Authorization': 'Bearer ' + cfg['token']}
        c.add(kind + '-health', lambda b=base, h=headers: get_json(b + '/health', h, timeout=8), 10)
        if kind == 'sandbox':
            c.add('batteries', lambda b=base, h=headers: get_json(b + '/batteries', h, timeout=7), 10)
    for key, url in config['json_sources'].items():
        c.add(key, lambda u=url: get_json(u, timeout=3), 5)
    fleet_headers = {'Authorization': 'Bearer ' + config['fleet_token']}
    c.add('fleet', lambda: get_json(config['fleet_url'] + '/api/fleet', fleet_headers, timeout=5), 15)
    for key, spec in config['cameras'].items():
        c.add('image-' + key, lambda k=key, s=spec: c.jpeg(k, s['url'], s.get('age_header', 'x-frame-age-ms')), 5)
    units = config.get('units', [])
    def services():
        result = subprocess.run(['systemctl', 'show', *units, '--property=Id,ActiveState,SubState,MainPID,ActiveEnterTimestampMonotonic,NRestarts,Result'],
                                capture_output=True, text=True, timeout=4)
        if result.returncode:
            raise ReadError('Service inspection failed')
        rows = [dict(line.split('=', 1) for line in group.splitlines() if '=' in line) for group in result.stdout.strip().split('\n\n')]
        uptime = float(Path('/proc/uptime').read_text().split()[0])
        for row in rows:
            started = int(row.get('ActiveEnterTimestampMonotonic', 0)) / 1000000
            row['started_at'] = time.time() - uptime + started if started else None
        return rows
    c.add('services', services, 15)
    return c
