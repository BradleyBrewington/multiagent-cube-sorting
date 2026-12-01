"""Run-scoped, revision-checked shared observations for sorting agents."""
import fcntl
import json
from pathlib import Path
import re
import time

from pens.shared_area import SharedArea


def scene(root, agent, action, *, revision=None, object_id=None, value=None):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    with (root/'scene.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        path=root/'scene.json'
        state=json.loads(path.read_text()) if path.exists() else {'revision':0,'objects':{}}
        if action=='read':return state
        if action!='update':raise ValueError('Use read or update')
        if type(revision) is not int or revision!=state['revision']:
            raise ValueError('Shared scene changed; read its current revision before updating')
        if not isinstance(object_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',object_id):
            raise ValueError('Use a short stable cube/object ID')
        if not isinstance(value,dict) or len(json.dumps(value,allow_nan=False))>8000:
            raise ValueError('Observation must be a finite JSON object under 8000 characters')
        if 'position_m' in value and not value.get('frame'):
            raise ValueError('Every position must identify its coordinate frame')
        state['objects'][object_id]={'observation':value,'agent':agent,'updated_at':time.time()}
        if len(state['objects'])>1000:raise ValueError('Shared scene object limit reached')
        state['revision']+=1
        SharedArea.write(path,state)
        return state
