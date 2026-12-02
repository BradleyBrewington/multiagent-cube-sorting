from pathlib import Path
import subprocess,json,tarfile,shutil,concurrent.futures,re
S=Path(__file__).parent;W=Path(r'C:\dev\ArmFarm_init');D=Path(r'C:\Users\bmbre\Downloads')
RUNS={4:'e03e6aec-4e4a-4931-9152-f6f1bd10c730',6:'d7e42c7c-010e-4d66-bf09-8564f8017b28'}
def cmd(arm):
 c=['ssh','-F',str(W/'.armfarm/remote-inspect-ssh.conf'),'-o','BatchMode=yes','-o','ConnectTimeout=10']
 if arm=='gateway':return c+['protopi4','sudo python3 -']
 return ['ssh','-F','none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=10','-o','IdentitiesOnly=yes','-o','HostKeyAlias='+arm+'.local','-o','UserKnownHostsFile='+str(W/'.armfarm/rental-guest-known_hosts'),'-o','ProxyCommand=ssh -F "'+(W/'.armfarm/remote-inspect-ssh.conf').as_posix()+'" -W 127.0.0.1:220'+arm[-2:]+' protopi4','-i',str(Path.home()/('.ssh/armfarm_'+arm+'_ed25519')),'-p','220'+arm[-2:],'armfarm@127.0.0.1','sudo python3 -']
def work(arm):
 code='''import os,json,tarfile,sys,io
from pathlib import Path
RUNS=REPLACE_RUNS
ARM=REPLACE_ARM
t=tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz',compresslevel=1);found=[];excluded=[]
def add_tree(root,prefix):
 for p in sorted(root.rglob('*')):
  if not p.is_file() or p.is_symlink():continue
  if any(x in p.parts for x in ['.ssh','.codex','.claude','.git','__pycache__']) or p.name in ['mcp.json','auth.json','.env'] or p.suffix in ['.key','.pem']:
   excluded.append(str(p));continue
  t.add(p,arcname=prefix+'/'+str(p.relative_to(root)),recursive=False)
for n,rid in RUNS.items():
 prefix='run-%02d'%n
 if ARM=='gateway':
  root=Path('/var/lib/armfarm-server/pens')/rid
  if root.exists():add_tree(root,prefix+'/gateway');found.append(str(root))
 else:
  bases=[Path('/var/lib/armfarm/stations/armfarm'),Path('/var/backups')]
  for base in bases:
   for parent,dirs,files in os.walk(base):
    dirs[:]=[d for d in dirs if d not in ['.git','node_modules','venv','.venv','models','policies','.codex','.claude','.ssh']]
    p=Path(parent)
    if p.name==rid:
     group='workspaces' if 'pen-workspaces' in str(p) else 'run-files'
     add_tree(p,prefix+'/'+group+'/'+ARM+'/'+('backup-' if '/var/backups/' in str(p) else '')+str(len(found)));found.append(str(p));dirs[:]=[]
    elif 'episode.json' in files:
     try:e=json.loads((p/'episode.json').read_text())
     except:continue
     if rid in json.dumps(e):add_tree(p,prefix+'/episodes/'+ARM+'/'+p.name);found.append(str(p));dirs[:]=[]
doc=json.dumps({'arm':ARM,'found':found,'excluded':excluded}).encode();i=tarfile.TarInfo('collection/'+ARM+'.json');i.size=len(doc);t.addfile(i,io.BytesIO(doc));t.close()
'''.replace('REPLACE_RUNS',repr(RUNS)).replace('REPLACE_ARM',repr(arm))
 cache=S/'remote';cache.mkdir(exist_ok=True);dest=cache/(arm+'.tar.gz')
 if not dest.exists():
  with dest.with_suffix('.partial').open('wb') as f:
   p=subprocess.run(cmd(arm),input=code.encode(),stdout=f,stderr=subprocess.PIPE,timeout=900)
  if p.returncode:raise RuntimeError(arm+': '+p.stderr.decode()[:500])
  dest.with_suffix('.partial').replace(dest)
 with tarfile.open(dest) as t:
  for m in t:
   target=(S/'remote-extracted'/m.name).resolve();assert target.is_relative_to((S/'remote-extracted').resolve()) and m.isfile()
   target.parent.mkdir(parents=True,exist_ok=True)
   with t.extractfile(m) as a,target.open('wb') as b:shutil.copyfileobj(a,b)
 print(arm,dest.stat().st_size,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for f in concurrent.futures.as_completed([ex.submit(work,a) for a in ['gateway','arm-003','arm-004','arm-009','arm-008']]):
  try:f.result()
  except Exception as e:print('ERROR',str(e),flush=True)
