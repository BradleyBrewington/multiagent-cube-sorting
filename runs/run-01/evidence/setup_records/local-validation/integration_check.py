import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/availability-20261105'));from ops import gateway
math=(ROOT/'validation/capability-parity-20261118/math_probe.py').read_text()
script='''import sys,json,concurrent.futures,uuid,time
sys.path[:0]=['/opt/armfarm-server','/opt/armfarm-storage']
from pens.runtime import remote
from pens.model import readiness_error
math_source=MATH
run='c0606ccd-6ea7-4e1a-b574-5db8275f6cc8'
def go(a):
 try:
  p=remote(a,{'action':'preflight'});observation_error=readiness_error(p,motion=False);physical_error=readiness_error(p,motion=True)
  agent=str(uuid.uuid5(uuid.UUID(run),a));req={'run':run,'agent':agent,'settings_sha256':p['settings_sha256']}
  files=remote(a,dict(req,action='files',path='.'));tests={}
  for env,mode in [('robot','resources'),('ik','placo')]:
   code="import sys;from pathlib import Path;sys.argv=['probe',str(Path.cwd()),"+repr(mode)+"];exec("+repr(math_source)+")"
   tests[env]=remote(a,dict(req,action='analyze',environment=env,timeout=25,code=code))
  tests['isolation']=remote(a,dict(req,action='analyze',timeout=10,code="from pathlib import Path;import json;assert not Path('/run/armfarm-recording-armfarm/serial').exists();assert not Path('/dev/ttyACM0').exists();assert not Path('/var/lib/armfarm/stations/armfarm/settings.json').exists();print(json.dumps({'hardware_absent':True,'settings_absent':True}))"))
  return a,{'observation_error':observation_error,'physical_error':physical_error,'tests':tests,'files':files,'feedback_age_at_receipt_s':time.time()-p['recording']['latest']['t_wall']}
 except Exception as e:return a,{'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:print(json.dumps(dict(pool.map(go,['arm-003','arm-004','arm-008','arm-009']))))
'''.replace('MATH',ascii(math))
code="import subprocess,json; p=subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',"+ascii(script)+"],capture_output=True,text=True,timeout=150);print(json.dumps({'code':p.returncode,'out':p.stdout,'err':p.stderr}))"
r=gateway(code,timeout=175);assert r['code']==0,r
d=json.loads(r['out']);(OUT/'integration-check.json').write_text(json.dumps(d,indent=2))
for a,v in d.items():
 print(a,json.dumps({'error':v.get('error'),'observation_error':v.get('observation_error'),'tests':v.get('tests')}),flush=True)
