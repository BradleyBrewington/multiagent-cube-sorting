import concurrent.futures,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/astra-pens-20261118')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from remote_action import run
from rental.guest_remote import remote
assert json.loads(run("from server.store import Store\nfrom pens.store import Pens\nc=json.loads(Path('/etc/armfarm-server/config.json').read_text());print(json.dumps({'idle':not Pens(Store(c.get('dsn','dbname=armfarm'))).active_runs()}))"))['idle']
code='''import hashlib,json,os,re,shutil,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/opt/armfarm')
from runner.reset_agent import baseline
root=Path('/var/lib/armfarm/stations/armfarm').resolve();backup=Path('/var/backups/armfarm-repeat5-relaunch-20261120');assert not backup.exists()
active=subprocess.check_output(['systemctl','list-units','--state=active','--no-legend','--plain','armfarm-pen-*'],text=True)
assert not re.search(r'armfarm-pen-[0-9a-f]{8}-[0-9a-f]{8}',active),active
assert (root/'state/PAUSED').exists()
base=baseline()['files'];backup.mkdir(mode=0o700);records=[]
for name in ('pen-workspaces','pen-staging'):
 folder=root/name
 if not folder.exists():continue
 assert folder.resolve().parent==root and not folder.is_symlink()
 files=[]
 for p in folder.rglob('*'):
  if p.is_file():
   rel=p.relative_to(folder);parts=rel.parts;inside='/'.join(parts[2:]);digest=hashlib.sha256(p.read_bytes()).hexdigest()
   files.append({'path':str(rel),'bytes':p.stat().st_size,'sha256':digest,'baseline_identical':base.get(inside)==digest})
 records.append({'source':str(folder),'destination':str(backup/name),'files':files})
 folder.rename(backup/name)
result={'arm':json.loads((root/'settings.json').read_text())['designation'],'backup':str(backup),'records':records}
(backup/'inventory.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
'''
def one(arm):
 r=remote(arm,code,timeout=120,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(arm+'-cleanup.json')).write_text(json.dumps(r,indent=2))
 files=[f for d in r['records'] for f in d['files']]
 return dict(arm=arm,files_preserved=len(files),nonbaseline_files=sum(not f['baseline_identical'] for f in files),bytes=sum(f['bytes'] for f in files))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:print(json.dumps(list(pool.map(one,['arm-003','arm-004','arm-008','arm-009']))))
