import importlib.util,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
rid=json.loads((OUT/'run.json').read_text())['run_id']
script="""import time
from pens.live_bridge import request
rid=RID
s=request({'action':'snapshot','rid':rid,'trusted_operator':True});states={}
for e in s['events']:
 if e['type']=='agent.state':states[e['agent_id']]=e['data']['state']
assert s['run']['state'] in ('running','starting','stopping','stopped','completed'),s['run']['state']
receipt=request({'action':'stop','rid':rid,'trusted_operator':True,'actor':'operator: end run and retrieve timelapse'})
for _ in range(50):
 s=request({'action':'snapshot','rid':rid,'trusted_operator':True})
 if s['run']['state'] in ('stopped','completed','failed') and not s['archive']['buffered_bytes'] and s['archive']['journaled_records']==s['archive']['uploaded_records']:break
 time.sleep(.3)
assert s['run']['state'] in ('stopped','completed','failed'),s['run']['state']
print(json.dumps(s,default=str))
""".replace('RID',repr(rid))
s=json.loads(run(script,timeout=35));(OUT/'sealed-live-snapshot.json').write_text(json.dumps(s,indent=2));print(json.dumps({'state':s['run']['state'],'finished_at':s['run']['finished_at'],'archive':s['archive']}))
spec=importlib.util.spec_from_file_location('soccer_remote',ROOT/'validation/soccer-timelapse-20261119/remote.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
r=m.remote("import json,subprocess;subprocess.run(['systemctl','kill','--kill-whom=main','--signal=SIGTERM','arm-experiment-timelapse@"+rid+"'],check=True);print(json.dumps({'capture_stop_requested':True}))")
(OUT/'timelapse-stop.json').write_text(json.dumps(r,indent=2));print(r)
