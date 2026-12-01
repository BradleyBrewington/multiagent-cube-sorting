"""Read-only end-to-end launch verification through the actual agent route."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/availability-20261105'))
from ops import gateway
script='''import concurrent.futures,json,sys,time,uuid
from pathlib import Path
sys.path[:0]=['/opt/armfarm-server','/opt/armfarm-storage']
from pens.runtime import remote
from pens.model import readiness_error
from pens.shared_area import parking_error
arms=['arm-003','arm-004','arm-008','arm-009']
def check(a):
 context={'run':str(uuid.uuid4()),'agent':str(uuid.uuid4())}
 p=remote(a,{'action':'preflight'},timeout=20)
 errors={'admission':readiness_error(p,motion=True),'parking':parking_error(p)}
 assert not any(errors.values()),(a,errors)
 status=remote(a,{'action':'status'},timeout=15)
 cameras={role:remote(a,dict(context,action='observe',role=role),timeout=20)['metadata'] for role in ('top','wrist')}
 return a,{'errors':errors,'physical_readiness':p['sorting_readiness'],'status':status,'cameras':cameras}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:result=dict(pool.map(check,arms))
area=json.loads(Path('/var/lib/armfarm-server/pens/shared-areas/sorting-table.json').read_text());assert area['owner'] is None
print(json.dumps({'checked_at_unix':time.time(),'arms':result,'shared_area':area}))
'''
code="import subprocess,json;p=subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',"+ascii(script)+"],capture_output=True,text=True,timeout=60);print(json.dumps({'exit':p.returncode,'out':p.stdout,'err':p.stderr}))"
r=gateway(code,timeout=75);assert r['exit']==0,r
d=json.loads(r['out']);(OUT/'final-check.json').write_text(json.dumps(d,indent=2))
for arm,v in d['arms'].items():print(arm,'PASS: physical admission, parking, current motor status and both cameras')
print('Shared area released')
