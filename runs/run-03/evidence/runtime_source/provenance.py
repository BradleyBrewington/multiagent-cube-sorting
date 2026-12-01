"""Immutable collection identity derived from the trusted pen manifest."""
import hashlib
import json
import re


def collection_context(run, agent, operation, purpose, session=None, turn=None):
    config=run['manifest']['config']
    task_id=config.get('task_id')
    if not task_id: raise ValueError('Set a stable task ID on the pen before recording')
    if not re.fullmatch(r'[a-z0-9][a-z0-9._-]{0,99}', task_id): raise ValueError('Invalid task ID')
    task={'id':task_id,'version':config.get('task_version',1),'description':config['task'],
          'success_criteria':config['criteria']}
    return {'collection_mode':'pen','pen_id':str(run['pen_id']),'pen_run_id':str(run['id']),
        'run_id':str(run['id']),'pen_agent_id':agent['id'],'collector_name':agent['name'],
        'operation_id':operation,'attempt_id':operation,'session_id':session,'turn_id':turn,
        'provider':agent.get('provider','claude'),'model':agent['model'],'model_settings':{'effort':agent['effort']},
        'task_id':task_id,'task_version':task['version'],'task_definition':task,
        'task_sha256':hashlib.sha256(json.dumps(task,sort_keys=True).encode()).hexdigest(),
        'pen_revision':run['manifest']['pen_revision'],'episode_purpose':purpose,
        'provenance_status':'verified','permissions':run['controls']}
