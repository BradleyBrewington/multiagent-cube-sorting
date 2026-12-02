import json,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/availability-20261105'));from ops import gateway
arms=['arm-003','arm-004','arm-008','arm-009']
motion='''import json
import robot_resources as r
import recording
cap=json.load(open('capabilities.json'))
park=cap['parking_joints_deg']
with r.hardware() as bus:
 before=r.state(bus)
 assert max(abs(before['joints'][j]-v) for j,v in park.items())<1
 result=r.move(bus,{'shoulder_pan':park['shoulder_pan']+2},3,precision=True)
 assert result['precision']['reached'],result
 returned=r.move(bus,{'shoulder_pan':park['shoulder_pan']},3,precision=True)
 assert returned['precision']['reached'],returned
 recording.stop_recording(True,'Empty diagnostic pan-and-return passed; not a sorting or grasp attempt.')
 print(json.dumps({'diagnostic':'two-degree-pan-and-return','passed':True,'after':returned['state']['joints']}))'''
task='''Final launch diagnostic only. Do not sort, grasp, change calibration, reset faults, or command any movement beyond the exact supplied diagnostic code. Read SORTING_TOOLS.md and capabilities.json, inspect both camera images and arm_status. Claim your assigned arm. If acquired=false, another peer owns the shared area: use python to sleep 5 seconds and retry, up to 30 attempts while this run is active. Once acquired, call arm_execute exactly once with environment=robot, purpose=diagnostic, timeout=30 and the exact code below. If the call fails, returns an error or has unknown outcome, DO NOT retry or release; report it and stop. On success, observe both views, then release_arm; report pass and the observed parked state to a peer using send_message. Finish. This is an empty-gripper equipment check, not a successful sorting/grasp attempt.
CODE:
'''+motion
config={'name':'Four-arm launch verification','task_id':'sorting-launch-diagnostic-20261118','task_version':1,'task':task,'criteria':'Each arm completes one tiny pan-and-return diagnostic through exclusive shared-area ownership; all four finish parked, empty and released. No cubes moved.','duration_minutes':6,'access_mode':'context_tools','communication':True,'database':False,'motion':True,'arms':arms,'agents':[{'id':str(uuid.uuid4()),'name':'Launch check '+a,'model':'claude-opus-5-5','effort':'medium','task':'Assigned arm: '+a+'. '+task,'criteria':'One successful diagnostic, parked feedback, ownership released. No retries of physical calls.','arms':[a],'communication':True,'database':False,'loop':'once'} for a in arms]}
script='''import sys,json
from pathlib import Path
sys.path[:0]=['/opt/armfarm-server','/opt/armfarm-storage']
from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))
assert not any(set(r['manifest']['config']['arms']) & set(CONFIG['arms']) for r in p.active_runs()),'Another run owns the sorting group'
config=CONFIG;pen=p.save({'config':config});rid=p.start(str(pen['id']),pen['revision'],'operator:sorting-launch-verification');run=p.run(rid)
print(json.dumps({'pen_id':str(pen['id']),'revision':pen['revision'],'run_id':str(run['id']),'state':run['state'],'config':config}))'''.replace('CONFIG',ascii(config))
code="import subprocess,json;p=subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',"+ascii(script)+"],capture_output=True,text=True,timeout=25);print(json.dumps({'exit':p.returncode,'out':p.stdout,'err':p.stderr}))"
v=gateway(code,timeout=35);assert v['exit']==0,v
result=json.loads(v['out']);(OUT/'physical-pilot-run.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='config'}))
