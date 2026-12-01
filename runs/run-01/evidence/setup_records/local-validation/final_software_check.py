import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/availability-20261105'));from ops import gateway
script='''import concurrent.futures,hashlib,json,sys,uuid,time
sys.path[:0]=['/opt/armfarm-server','/opt/armfarm-storage']
from pens.runtime import remote
from pens.shared_area import SharedArea
from pens.model import readiness_error
run=str(uuid.uuid4())
def go(a):
 req={'run':run,'agent':str(uuid.uuid4())}
 p=remote(a,{'action':'preflight'});error=readiness_error(p,motion=False)
 guide=remote(a,dict(req,action='files',path='SORTING_TOOLS.md'))
 images={}
 for role in ('top','wrist'):
  image=remote(a,dict(req,action='observe',role=role));images[role]=image['metadata']
 try:status=remote(a,{'action':'status'})
 except Exception as exc:status={'error':str(exc)}
 return a,{'observation_error':error,'guide_sha256':hashlib.sha256(guide['text'].encode()).hexdigest(),'cameras':images,'status':status,'physical_readiness':p['sorting_readiness']}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: arms=dict(pool.map(go,['arm-003','arm-004','arm-008','arm-009']))
print(json.dumps({'checked_at_unix':time.time(),'arms':arms,'shared_areas':SharedArea(None).snapshot()}))
'''
code="import subprocess,json;r=subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',"+ascii(script)+"],capture_output=True,text=True,timeout=75);print(json.dumps({'exit':r.returncode,'out':r.stdout,'err':r.stderr}))"
r=gateway(code,timeout=90);assert r['exit']==0,r
d=json.loads(r['out']);(OUT/'final-software-check.json').write_text(json.dumps(d,indent=2))
for a,v in d['arms'].items():
 assert v['observation_error'] is None,(a,v)
 assert v['guide_sha256']==__import__('hashlib').sha256((OUT/'SORTING_TOOLS.md').read_text(encoding='utf-8').encode()).hexdigest()
 assert v['status'].get('fault_bits')==[0]*6,(a,v)
 print(a,'PASS: current cameras, feedback and fresh tool package; physical acceptance pending')
assert d['shared_areas']['sorting-table']['owner'] is None
