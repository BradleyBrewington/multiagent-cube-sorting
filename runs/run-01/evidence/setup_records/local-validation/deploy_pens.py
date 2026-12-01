import concurrent.futures,hashlib,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/availability-20261105')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from ops import gateway
from rental.guest_remote import remote
assert json.loads((OUT/'software-tests.json').read_text())['exit']==0,'Software tests must pass first'
names=['model.py','runtime.py','mcp.py','shared_area.py','scene.py','station.py','static/app.js','static/index.html']
files={n:(ROOT/'pens'/n).read_text(encoding='utf-8') for n in names}
pins=[line for line in (ROOT/'.armfarm/rental-guest-known_hosts').read_text().splitlines() if line.strip() and any(a+'.local' in line.split()[0].split(',') for a in ['arm-003','arm-004','arm-008','arm-009'])]
assert len(pins)==4
payload={'files':files,'pins':pins}
code='''import json,os,pwd,shutil,subprocess,hashlib
from pathlib import Path
payload=PAYLOAD
check="import json,psycopg;from pathlib import Path;c=json.loads(Path('/etc/armfarm-server/config.json').read_text());db=psycopg.connect(c.get('dsn','dbname=armfarm'));assert not db.execute(\\"select id from pen_runs where state in ('queued','starting','running','stopping')\\").fetchall(), 'Active pens exist'"
subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',check],check=True,capture_output=True,text=True)
backup=Path('/var/backups/armfarm-sorting-20261118');backup.mkdir(mode=0o700,exist_ok=True)
def install(path,content,uid=0,gid=0,mode=0o644):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);saved=backup/str(p).lstrip('/')
 if p.exists() and not saved.exists():saved.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,saved)
 if p.suffix=='.py':compile(content,str(p),'exec')
 tmp=p.with_name(p.name+'.sorting-new');tmp.write_text(content);os.chown(tmp,uid,gid);tmp.chmod(mode);tmp.replace(p)
for name,source in payload['files'].items():install('/opt/armfarm-server/pens/'+name,source)
routes_path=Path('/etc/armfarm-server/pen-station-routes.json');routes=json.loads(routes_path.read_text()) if routes_path.exists() else {}
routes.update({a:{'host':'127.0.0.1','port':22000+int(a[-3:])} for a in ['arm-003','arm-004','arm-008','arm-009']})
install(routes_path,json.dumps(routes,indent=2))
install('/etc/armfarm-server/shared-areas.json',json.dumps({'areas':{'sorting-table':{'arms':['arm-003','arm-004','arm-008','arm-009'],'mode':'exclusive-until-verified-parking'}}},indent=2))
u=pwd.getpwnam('armfarm')
state=Path('/var/lib/armfarm-server/pens/shared-areas');state.mkdir(parents=True,exist_ok=True)
for path in [state,*state.iterdir()]:
 assert not path.is_symlink(), 'Unexpected shared-area symlink'
 os.chown(path,u.pw_uid,u.pw_gid);path.chmod(0o700 if path.is_dir() else 0o600)
p=Path('/var/lib/armfarm-server/pens/known_hosts');known=p.read_text()
for line in payload['pins']:
 if line not in known.splitlines():known=known.rstrip()+'\\n'+line+'\\n'
install(p,known,u.pw_uid,u.pw_gid,0o600)
subprocess.run(['systemctl','restart','armfarm-pens','armfarm-pen-worker'],check=True,capture_output=True,text=True)
print(json.dumps({'files':{n:hashlib.sha256(s.encode()).hexdigest() for n,s in payload['files'].items()},'routes':routes,'backup':str(backup),'physical_launch_blocked_until_acceptance':True}))
'''.replace('PAYLOAD',ascii(payload))
r=gateway(code,timeout=70);(OUT/'gateway-deployment.json').write_text(json.dumps(r,indent=2));print('gateway',json.dumps(r))
station_code='''from pathlib import Path
import hashlib,json,os,shutil,sys,pwd
sys.dont_write_bytecode=True
source=SOURCE
root=Path('/var/lib/armfarm/stations/armfarm');c=json.loads((root/'settings.json').read_text());w=root/c['workspace'];base=Path('/opt/armfarm/reset-baseline');backup=Path('/var/backups/armfarm-sorting-20261118')
def install(p,text):
 p=Path(p);saved=backup/str(p).lstrip('/')
 if p.exists() and not saved.exists():saved.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,saved)
 tmp=p.with_name(p.name+'.sorting-new');tmp.write_text(text);tmp.chmod(0o644);tmp.replace(p)
compile(source,'station.py','exec');install('/opt/armfarm/pens/station.py',source)
manifest=json.loads((base/'manifest.json').read_text())
for name in ['AGENTS.md','SORTING_TOOLS.md','capabilities.json']:
 content=(w/name).read_text();install(base/name,content);manifest['files'][name]=hashlib.sha256(content.encode()).hexdigest()
manifest['sha256']=hashlib.sha256(json.dumps(manifest['files'],sort_keys=True).encode()).hexdigest();install(base/'manifest.json',json.dumps(manifest,indent=2))
install(root/'state/sorting-readiness.json',json.dumps({'physical_validated':False,'error':'Awaiting clear workspace, parking and geometry acceptance','arm':c['designation']},indent=2))
sys.path.insert(0,'/opt/armfarm');from pens.station import preflight
r=preflight();print(json.dumps({'arm':r['arm'],'calibration_error':r['calibration_error'],'sorting_readiness':r['sorting_readiness'],'home':r.get('home'),'freshness_version':r['freshness_version']}))
'''.replace('SOURCE',ascii(files['station.py']))
def deploy(a):
 r=remote(a,station_code,timeout=35,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(a+'-pens-deployment.json')).write_text(json.dumps(r,indent=2));return r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
 for r in p.map(deploy,['arm-003','arm-004','arm-008','arm-009']):print(json.dumps(r))
