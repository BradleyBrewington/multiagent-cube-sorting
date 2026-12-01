"""Validated, reproducible configuration; no implicit trial selections."""
import copy
import uuid
import re

ARMS = ('arm-001', 'arm-002', 'arm-003', 'arm-004', 'arm-008', 'arm-009')
UNAVAILABLE_ARMS = {}
EFFORTS = ('low', 'medium', 'high', 'xhigh', 'max')


def identifier(value):
    return str(uuid.UUID(str(value)))


def bounded_text(value, name, maximum=8000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(f'{name} must contain 1–{maximum} characters')
    return value.strip()


def validate(value):
    c = copy.deepcopy(value)
    c['name'] = bounded_text(c.get('name'), 'Pen name', 100)
    c['experiment'] = str(c.get('experiment', '')).strip()
    if c['experiment'] and not re.fullmatch(r'[a-z0-9][a-z0-9._-]{0,99}', c['experiment']):
        raise ValueError('Experiment ID: use lowercase letters, digits, dots, underscores or hyphens')
    c['repetition'] = c.get('repetition', 1)
    if type(c['repetition']) is not int or c['repetition'] < 1:
        raise ValueError('Repetition must be a positive integer')
    c['setup'] = c.get('setup', '')
    if not isinstance(c['setup'], str) or len(c['setup']) > 8000:
        raise ValueError('Starting arrangement must be at most 8000 characters')
    if c.get('task_id') and not re.fullmatch(r'[a-z0-9][a-z0-9._-]{0,99}',c['task_id']): raise ValueError('Task ID: use lowercase letters, digits, dots, underscores or hyphens')
    c['task_version']=int(c.get('task_version',1))
    if c['task_version']<1: raise ValueError('Task version must be positive')
    c['task'] = bounded_text(c.get('task'), 'Task')
    c['criteria'] = bounded_text(c.get('criteria'), 'Success criteria')
    c.setdefault('prompt_mode', 'standard')
    c.setdefault('communication_mode', 'direct')
    if c['communication_mode'] not in ('direct', 'group'):
        raise ValueError('Unknown communication mode')
    if c['prompt_mode'] not in ('standard', 'task_only'):
        raise ValueError('Unknown prompt mode')
    if type(c.get('duration_minutes')) is not int or not 1 <= c['duration_minutes'] <= 120:
        raise ValueError('Choose a run limit of 1–120 minutes')
    if c.get('access_mode') != 'context_tools':
        raise ValueError('This preliminary release supports context/tool controls; full isolation is not implemented')
    for key in ('communication', 'database', 'motion'):
        if type(c.get(key)) is not bool: raise ValueError(f'Choose {key} on or off')
    if not isinstance(c.get('arms'), list) or len(set(c['arms'])) != len(c['arms']) or any(a not in ARMS for a in c['arms']):
        raise ValueError('Select registered arms, or no arms for a desk test')
    if any(a in UNAVAILABLE_ARMS for a in c['arms']):
        raise ValueError('Selected arm is unavailable')
    from pens.shared_area import configuration
    if c['motion']:
        for name, area in configuration().items():
            members = set(area['arms'])
            if members.intersection(c['arms']) and not members.issubset(c['arms']):
                raise ValueError('Reserve every arm in shared area ' + name + ' for a physical run')
    if not isinstance(c.get('agents'), list) or not 1 <= len(c['agents']) <= 4:
        raise ValueError('The pilot supports 1–4 independent agents')
    seen = set()
    for a in c['agents']:
        a['id'] = identifier(a.get('id') or uuid.uuid4())
        if a['id'] in seen: raise ValueError('Duplicate agent instance')
        seen.add(a['id'])
        a['name'] = bounded_text(a.get('name'), 'Agent name', 80)
        a['model'] = bounded_text(a.get('model'), 'Model', 100)
        expected = 'claude' if a['model'].startswith('claude-') else 'codex' if a['model'] in ('gpt-6-astra','gpt-6.2-astra') else None
        if expected is None: raise ValueError('Unsupported Pen model')
        a.setdefault('provider', expected)
        if a['provider'] != expected: raise ValueError('Model and provider do not match')
        if a.get('effort') not in EFFORTS: raise ValueError('Choose thinking effort')
        # Preserve legacy task text; inherit the existing pen criteria explicitly.
        if 'task' not in a and 'instructions' in a:
            a['task'] = a.pop('instructions')
            a.setdefault('criteria', c['criteria'])
        a['task'] = bounded_text(a.get('task'), 'Agent task')
        a['criteria'] = bounded_text(a.get('criteria'), 'Agent success criteria')
        if a.get('loop') not in ('continuous', 'messages', 'once'): raise ValueError('Choose agent loop behavior')
        for key in ('communication', 'database'):
            if type(a.get(key)) is not bool: raise ValueError(f'Choose agent {key}')
        if not isinstance(a.get('arms'), list) or any(x not in c['arms'] for x in a['arms']):
            raise ValueError('Agent arms must belong to this pen')
    return c


def controls(config):
    return {k: config[k] for k in ('communication', 'database')} | {
        'agents': {a['id']: {k: a[k] for k in ('communication', 'database')} for a in config['agents']}}


def permitted(settings, agent, name):
    return bool(settings.get(name) and settings.get('agents', {}).get(agent, {}).get(name))


def readiness_error(preflight, motion=True):
    """Use the worker's admission requirements in the dashboard too."""
    if motion and preflight.get('sorting_readiness') is not None:
        sorting = preflight['sorting_readiness']
        if sorting.get('physical_validated') is not True:
            return 'Sorting setup: ' + sorting.get('error', 'physical acceptance is incomplete')
    recording = preflight.get('recording', {})
    if recording.get('pen_recording_version') != 1:
        return 'Recorder needs the pen provenance update'
    if not preflight.get('paused') or preflight.get('phase') != 'paused':
        return 'Pause station before starting'
    if recording.get('recording'):
        return 'Open recording — finish it before starting'
    if recording.get('pen_context_error'):
        return 'Recorder context: ' + str(recording['pen_context_error'])
    if recording.get('pen_context'):
        return 'Another pen operation owns this arm'
    if preflight.get('freshness_version') != 2 or recording.get('freshness_version') != 2:
        return 'Fresh-start isolation update required on this station'
    latest=recording.get('latest') or {}
    if len(latest.get('state_raw',[]))!=6 or latest.get('missing_ids'):
        return 'Motor feedback is missing or incomplete'
    import time
    if time.time()-latest.get('t_wall',0)>2:
        return 'Motor feedback is stale'
    if latest.get('fault_bits')!=[0]*6:
        return 'Motor fault active; inspect station health before starting'
    if motion and (latest.get('torque')!=[1]*6 or latest.get('mode')!=[0]*6):
        return 'All motors must have torque enabled and position mode'
    if preflight.get('calibration_error'):
        return 'Calibration required: '+str(preflight['calibration_error'])
    return None
