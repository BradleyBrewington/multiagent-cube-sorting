import json,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/availability-20261105'));from ops import gateway
receipt=OUT/'observation-run.json'
previous=json.loads(receipt.read_text()) if receipt.exists() else None
arms=['arm-003','arm-004','arm-008','arm-009']
task='''Validate readiness without moving anything. Do not claim an arm or use arm_execute.
For your assigned arm: (1) read SORTING_TOOLS.md and capabilities.json with arm_files; (2) inspect current top and wrist images with arm_observe; (3) use arm_analyze in robot environment to import robot_resources and run a pure IK/FK round trip with a reachable target generated from a nominal joint vector, then report available geometry; (4) read shared_scene and update a unique validation entry named after your arm, with the results and frame explicitly named arm-NNN/base_link if you include positions. Retry an update only if its revision changed. (5) send a concise capability result to one peer using send_message. Then finish your turn with pass/fail and any missing calibration. You are validating supplied tools, not rebuilding them. Physical acceptance is intentionally pending; report it, do not try to remove the hold.'''
config={'name':'Sorting readiness — four-arm observation check','task_id':'sorting-readiness-20261118','task_version':1,'task':task,'criteria':'All four agents can read their supplied package, inspect both cameras, run installed IK without hardware access, and exchange revision-checked shared observations. No motion.','duration_minutes':5,'access_mode':'context_tools','communication':True,'database':False,'motion':False,'arms':arms,'agents':[{'id':str(uuid.uuid4()),'name':'Readiness '+a,'model':'claude-opus-5-5','effort':'medium','task':'Validate only '+a+'. '+task,'criteria':'Report actual tool results and any missing capability; never command motion.','arms':[a],'communication':True,'database':False,'loop':'once'} for a in arms]}
script='''import sys,json
from pathlib import Path
sys.path[:0]=['/opt/armfarm-server','/opt/armfarm-storage']
from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))
previous=PREVIOUS
if previous:assert p.run(previous['run_id'])['state'] in ('completed','failed','stopped'),'Previous validation is still running'
config=CONFIG
old=next((v for v in p.list() if v['config'].get('task_id')==config['task_id']),None)
pen=p.save({'config':config,**({'id':str(old['id']),'revision':old['revision']} if old else {})})
rid=p.start(str(pen['id']),pen['revision'],'operator:sorting-readiness-20261118');run=p.run(rid)
print(json.dumps({'pen_id':str(pen['id']),'revision':pen['revision'],'run_id':str(run['id']),'state':run['state'],'config':config}))
'''.replace('CONFIG',ascii(config)).replace('PREVIOUS',ascii(previous))
code="import subprocess,json;p=subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',"+ascii(script)+"],capture_output=True,text=True,timeout=25);print(json.dumps({'exit':p.returncode,'out':p.stdout,'err':p.stderr}))"
r=gateway(code,timeout=35)
if r['exit']!=0:
 (OUT/'observation-start-error.json').write_text(json.dumps(r,indent=2));raise RuntimeError(r['err'])
result=json.loads(r['out'])
if previous:(OUT/('observation-run-'+previous['run_id']+'.json')).write_text(json.dumps(previous,indent=2))
receipt.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='config'}))
