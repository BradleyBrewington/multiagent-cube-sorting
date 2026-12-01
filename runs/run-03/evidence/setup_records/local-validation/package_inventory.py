import json,os,sys,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
inv=json.loads((OUT/'raw-inventory.json').read_text())
def check(arm):
 ids=[x['episode_id'] for x in inv['episodes'] if x['arm']==arm]
 script='''import json,os
from pathlib import Path
ids=set(IDS);root=Path('/var/lib/armfarm/stations/armfarm')
episodes={};runfiles=[]
for parent,dirs,files in os.walk(root):
 dirs[:]=[d for d in dirs if d not in ('.git','node_modules','venv','.venv','models','policies')]
 p=Path(parent)
 if p.name in ids:
  episodes[p.name]={'root':str(p),'files':[{'path':str(x.relative_to(p)),'bytes':x.stat().st_size} for x in p.rglob('*') if x.is_file()]};dirs[:]=[]
 if p.name=='0eb4265e-e3c7-4975-988a-55c9e924c731':
  runfiles.append({'root':str(p),'files':[{'path':str(x.relative_to(p)),'bytes':x.stat().st_size} for x in p.rglob('*') if x.is_file()]});dirs[:]=[]
print(json.dumps({'arm':ARM,'episodes':episodes,'missing':sorted(ids-set(episodes)),'runfiles':runfiles}))
'''.replace('IDS',repr(ids)).replace('ARM',repr(arm))
 return remote(arm,script,timeout=70,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 results=list(pool.map(check,['arm-003','arm-004','arm-008','arm-009']))
(OUT/'station-package-inventory.json').write_text(json.dumps(results,indent=2))
for x in results:print(json.dumps({'arm':x['arm'],'episodes':len(x['episodes']),'missing':x['missing'],'bytes':sum(f['bytes'] for ep in x['episodes'].values() for f in ep['files']),'runfiles':[(r['root'],len(r['files'])) for r in x['runfiles']]}))
