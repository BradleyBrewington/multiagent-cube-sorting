import concurrent.futures,json,os,subprocess,sys,tarfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
PACKAGE=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw')
PACKAGE.mkdir(exist_ok=True)
CACHE=OUT/'package-transfer';CACHE.mkdir(exist_ok=True)
RID='0eb4265e-e3c7-4975-988a-55c9e924c731'
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.endpoints import SSH_ENDPOINTS

COMMON='''import json,sys,tarfile,io,hashlib
from pathlib import Path
t=tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz',compresslevel=1)
inventory=[]
prior={}
def blob(name,data):
 info=tarfile.TarInfo(name);info.size=len(data);t.addfile(info,io.BytesIO(data))
def document(name,data):blob(name,json.dumps(data,ensure_ascii=False,default=str,indent=2).encode())
def source(path,name):
 path=Path(path)
 if path.is_symlink():raise RuntimeError('Unexpected symbolic link: '+str(path))
 old=prior.get(name)
 if old and path.stat().st_size==old['bytes']:
  with path.open('rb') as previous:current_hash=hashlib.file_digest(previous,'sha256').hexdigest()
  if current_hash==old['sha256']:
   inventory.append(old);return
 info=t.gettarinfo(str(path),arcname=name);digest=hashlib.sha256()
 class Reader:
  def read(self,n=-1):
   data=stream.read(n);digest.update(data);return data
 with path.open('rb') as stream:t.addfile(info,Reader())
 inventory.append({'source_path':str(path),'package_path':name,'bytes':info.size,'sha256':digest.hexdigest()})
'''

def command(arm=None):
 if arm is None:
  return ['ssh','-F',str(ROOT/'validation/availability-20261105/ssh.conf'),'protopi4','sudo -u armfarm /opt/armfarm-storage/venv/bin/python -']
 address,port=SSH_ENDPOINTS[arm]
 config=ROOT/'.armfarm/remote-inspect-ssh.conf'
 return ['ssh','-F','none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=10','-o','IdentitiesOnly=yes','-o','HostKeyAlias='+arm+'.local','-o','UserKnownHostsFile='+str(ROOT/'.armfarm/rental-guest-known_hosts'),'-o','ProxyCommand=ssh -F "'+config.as_posix()+'" -W '+address+':'+str(port)+' protopi4','-i',str(Path.home()/('.ssh/armfarm_'+arm+'_ed25519')),'-p',str(port),'armfarm@'+address,'sudo python3 -']

def collect(label,script,arm=None):
 manifest=PACKAGE/'records'/(('gateway' if arm is None else arm)+'_source_files.json')
 if manifest.exists():
  previous={row['package_path']:row for row in json.loads(manifest.read_text(encoding='utf-8')) if (PACKAGE/row['package_path']).is_file()}
  script=script.replace('prior={}','prior='+repr(previous),1)
 target=CACHE/(label+'.tar.gz');err=CACHE/(label+'.stderr')
 if not target.exists():
  partial=target.with_suffix('.partial')
  with partial.open('wb') as dest,err.open('wb') as errors:
   p=subprocess.Popen(command(arm),stdin=subprocess.PIPE,stdout=dest,stderr=errors)
   p.stdin.write(script.encode());p.stdin.close()
   code=p.wait(timeout=1200)
  if code:raise RuntimeError(label+': '+err.read_text(errors='replace')[-1500:])
  partial.rename(target)
 with tarfile.open(target,'r:gz') as archive:
  for member in archive:
   dest=(PACKAGE/member.name).resolve()
   assert dest.is_relative_to(PACKAGE.resolve()) and member.isfile(),member.name
   dest.parent.mkdir(parents=True,exist_ok=True)
   with archive.extractfile(member) as src,dest.open('wb') as dst:
    import shutil;shutil.copyfileobj(src,dst)
 print(json.dumps({'collected':label,'transfer_bytes':target.stat().st_size}),flush=True)
 # Verify the extracted source files before discarding this task's temporary transfer copy.
 import hashlib
 manifest=PACKAGE/'records'/(('gateway' if arm is None else arm)+'_source_files.json')
 for row in json.loads(manifest.read_text(encoding='utf-8')):
  path=PACKAGE/row['package_path']
  assert path.stat().st_size==row['bytes']
  with path.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']
 assert target.resolve().parent==CACHE.resolve()
 target.unlink()

gateway_script=COMMON+'''
sys.path[:0]=['/opt/armfarm-server','/opt/armfarm-storage']
from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')));rid=RID
export=p.export(rid)
document('records/run.json',export['run'])
for key in ('events','messages'):
 blob('records/'+key+'.jsonl',b''.join((json.dumps(row,ensure_ascii=False,default=str)+'\\n').encode() for row in export[key]))
with p.store.connect() as db:
 eps=db.execute('SELECT * FROM pen_episode_links WHERE pen_run_id=%s ORDER BY arm,episode_id',(rid,)).fetchall()
 document('records/episode_links.json',eps)
root=Path('/var/lib/armfarm-server/pens')/rid
excluded=[]
for path in sorted(root.rglob('*')):
 if not path.is_file():continue
 if path.name=='mcp.json':excluded.append({'source_path':str(path),'reason':'runtime_capability_token'});continue
 source(path,'gateway/'+str(path.relative_to(root)))
document('records/gateway_source_files.json',inventory)
document('records/excluded_files.json',excluded)
t.close()
'''.replace('RID',repr(RID))

station_inventory=json.loads((OUT/'station-package-inventory.json').read_text())
tasks=[('gateway',gateway_script,None)]
for station in station_inventory:
 arm=station['arm'];files=[]
 for eid,episode in station['episodes'].items():
  for f in episode['files']:files.append((episode['root']+'/'+f['path'],'episodes/'+arm+'/'+eid+'/'+f['path']))
 for group in station['runfiles']:
  category='workspaces' if '/pen-workspaces/' in group['root'] else 'cancellations'
  for f in group['files']:files.append((group['root']+'/'+f['path'],category+'/'+arm+'/'+f['path']))
 script=COMMON+'\nfor path,name in '+repr(files)+":source(path,name)\ndocument('records/"+arm+"_source_files.json',inventory)\nt.close()\n"
 tasks.append((arm,script,arm))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 jobs=[pool.submit(collect,*args) for args in tasks]
 while jobs:
  done,unused=concurrent.futures.wait(jobs,timeout=20,return_when=concurrent.futures.FIRST_COMPLETED)
  for j in done:j.result();jobs.remove(j)
  if not done:print(json.dumps({'transfers':[{'name':p.name,'bytes':p.stat().st_size} for p in CACHE.glob('*.partial')]}),flush=True)
print(json.dumps({'package_directory':str(PACKAGE),'collection_complete':True}),flush=True)
