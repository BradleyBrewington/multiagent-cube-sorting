"""Refresh the shared quickstart without changing physical acceptance."""
import concurrent.futures, json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/availability-20261105')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
from ops import gateway
check=r"""import subprocess,json
script="import json,psycopg;from pathlib import Path;c=json.loads(Path('/etc/armfarm-server/config.json').read_text());db=psycopg.connect(c.get('dsn','dbname=armfarm'));print(json.dumps(db.execute(\"select id::text from pen_runs where state in ('queued','starting','running','stopping')\").fetchall()))"
r=subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',script],capture_output=True,text=True,check=True)
print(json.dumps({'active':json.loads(r.stdout)}))
"""
assert not gateway(check)['active'],'Wait for active Pens to finish'
source=(OUT/'SORTING_TOOLS.md').read_text(encoding='utf-8')
code=r'''import hashlib,json,os,pwd,sys
from pathlib import Path
root=Path('/var/lib/armfarm/stations/armfarm'); c=json.loads((root/'settings.json').read_text()); w=root/c['workspace']; base=Path('/opt/armfarm/reset-baseline')
guide=GUIDE
u=pwd.getpwnam('armfarm'); manifest=json.loads((base/'manifest.json').read_text())
for parent in (w,base):
 for name,text in [('SORTING_TOOLS.md',guide),('AGENTS.md','Read SORTING_TOOLS.md before using this workspace. Respect its physical acceptance hold and per-arm calibration.\n')]:
  p=parent/name;tmp=p.with_suffix('.sorting-new');tmp.write_text(text);tmp.chmod(0o644);os.chown(tmp,u.pw_uid if parent==w else 0,u.pw_gid if parent==w else 0);tmp.replace(p)
for name in ('SORTING_TOOLS.md','AGENTS.md'):manifest['files'][name]=hashlib.sha256((base/name).read_bytes()).hexdigest()
manifest['sha256']=hashlib.sha256(json.dumps(manifest['files'],sort_keys=True).encode()).hexdigest()
p=base/'manifest.json';tmp=p.with_suffix('.sorting-new');tmp.write_text(json.dumps(manifest,indent=2));tmp.chmod(0o644);tmp.replace(p)
sys.path.insert(0,'/opt/armfarm');from runner.reset_agent import baseline;baseline(base)
print(json.dumps({'arm':c['designation'],'guide_sha256':manifest['files']['SORTING_TOOLS.md'],'baseline_verified':True,'physical_validated':json.loads((root/'state/sorting-readiness.json').read_text()).get('physical_validated')}))
'''.replace('GUIDE',ascii(source))
def go(a):return remote(a,code,timeout=30,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: result=list(pool.map(go,['arm-003','arm-004','arm-008','arm-009']))
(OUT/'guide-deployment.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
