"""Build and activate verified per-arm sorting workspaces without motor writes."""
import ast,concurrent.futures,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
writer_src=(ROOT/'runner/station_config.py').read_text()
node=next(n for n in ast.parse(writer_src).body if isinstance(n,ast.FunctionDef) and n.name=='write_text')
writer=ast.get_source_segment(writer_src,node)
gateway=json.loads((OUT/'gateway-before.json').read_text())
station_source=json.loads((ROOT/'validation/capability-parity-20261118/gateway.json').read_text())['/opt/armfarm-server/pens/station.py']
auth=json.loads((OUT/'arm-003-restore-inputs.json').read_text())['auth_pen_lines'][0]
guide='''# Four-arm sorting workspace

This workspace supplies the shared, versioned tools. Do not implement a replacement IK solver.
Use /opt/armfarm/venv/bin/python for tools/robot_resources.py and geometry/planning modules.
Use /opt/armfarm/ik-venv/bin/python for tools/ik.py (position-only Placo).
Metres and degrees are different units. Base coordinates are local to the named arm.
Read ROBOT_RESOURCES.md, robot_geometry.json and capabilities.json before motion.
Use the fitted fixed-tip reference and measured aperture axis where available. Never infer an unavailable measurement from another arm.
The configured operating limits are mandatory. A successful IK result is not a collision-free trajectory.
Shared-area ownership must be acquired before physical operations and retained until the arm reaches its verified parking pose. Never hand off ownership while an arm occupies the shared area.
Use fresh top and wrist images to identify numbered cubes. A cube's printed identity and destination are task data, not fixed coordinates in this package.
Report capability errors immediately. Do not spend agent time installing existing libraries, searching historical experiments or rebuilding supplied solvers.
'''
payload={'writer':writer,'station_source':station_source,'auth':auth,'guide':guide}
code='''import ast,hashlib,json,os,pwd,shutil,sys,time,socket,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
payload=PAYLOAD
root=Path('/var/lib/armfarm/stations/armfarm');sp=root/'settings.json';config=json.loads(sp.read_text());arm=config['designation'];assert arm==socket.gethostname()
backup=Path('/var/backups/armfarm-sorting-20261118');backup.mkdir(mode=0o700,exist_ok=True)
def save(p):
 p=Path(p);dest=backup/str(p).lstrip('/')
 if p.exists() and not dest.exists():dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
def install(p,text,mode=0o644,uid=0,gid=0):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);save(p)
 if p.suffix=='.py':compile(text,str(p),'exec')
 tmp=p.with_name(p.name+'.sorting-new');tmp.write_text(text);os.chmod(tmp,mode);os.chown(tmp,uid,gid);tmp.replace(p)
path=Path('/opt/armfarm/runner/station_config.py');source=path.read_text();node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='write_text');old=ast.get_source_segment(source,node)
if old!=payload['writer']:install(path,source.replace(old,payload['writer'],1))
sys.path.insert(0,'/opt/armfarm')
from runner import reset_agent,commissioning
from runner.station_config import write_json
base=Path('/opt/armfarm/reset-baseline');manifest=reset_agent.baseline(base)
source=root/Path(config['motor_calibration']['file']).parents[2]
old= json.loads((source/'calibration/ready.json').read_text())
assert old['hostname']==arm and old.get('calibration_accepted',old.get('home_reached')) is True
files=dict(old['files']);files['calibration/ready.json']=reset_agent.sha(source/'calibration/ready.json')
for name in [config['assets']['home'],'config/motors/'+arm+'.json']:
 files[name]=reset_agent.sha(source/name)
for name,digest in files.items():assert reset_agent.sha(reset_agent.inside(source,name))==digest,name
new=root/'prepared/sorting-20261118/workspace'
assert not new.exists(),'Workspace already staged; inspect before rerunning'
new.mkdir(parents=True)
for origin,items in [(base,manifest['files']),(source,files)]:
 for name,digest in items.items():
  src=reset_agent.inside(origin,name);dst=reset_agent.inside(new,name)
  if dst.exists():assert reset_agent.sha(dst)==digest,'Conflicting asset: '+name
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
profile=json.loads((new/'robot_geometry.json').read_text());assert profile['robot_id']==arm
assert reset_agent.sha(new/'robot_geometry.json')==reset_agent.sha(new/'tools/robot_geometry.json')
caps={'version':1,'arm':arm,'software_package':'sorting-20261118','physical_validated':False,'shared_area':'sorting-table','kinematics':'supplied','pixel_projection':bool(profile.get('projection')),'aperture_axis':profile.get('tool_reference',{}).get('aperture_axis_tool'),'operating_limits_deg':profile.get('operating_limits_deg',{}),'notes':'Physical acceptance pending. Do not launch motion.'}
(new/'capabilities.json').write_text(json.dumps(caps,indent=2));(new/'AGENTS.md').write_text(payload['guide']);(new/'SORTING_TOOLS.md').write_text(payload['guide'])
u=pwd.getpwnam('armfarm')
for p in [new,*new.rglob('*')]:os.chown(p,u.pw_uid,u.pw_gid)
candidate=dict(config);candidate['workspace']=str(new.relative_to(root));candidate['motor_calibration']=dict(config['motor_calibration'],file=str((new/'config/motors'/f'{arm}.json').relative_to(root)))
error=commissioning.readiness_error(sp,candidate)
assert error is None,error
preserved=reset_agent.preserved(sp,candidate)
save(sp);write_json(sp,candidate)
assert sp.stat().st_uid==u.pw_uid
install('/opt/armfarm/pens/__init__.py','')
install('/opt/armfarm/pens/station.py',payload['station_source'])
keypath=Path('/home/armfarm/.ssh/authorized_keys');current=keypath.read_text()
if payload['auth'] not in current.splitlines():install(keypath,current.rstrip()+'\\n'+payload['auth']+'\\n',0o600,u.pw_uid,u.pw_gid)
# Stop only unused failed auxiliaries; do not touch cameras, recorder or other arms.
aux={}
for unit in ['armfarm-placement.service','armfarm-benchmark-sync.timer','armfarm-benchmark-sync.service']:
 r=subprocess.run(['systemctl','is-enabled',unit],capture_output=True,text=True);aux[unit]=r.stdout.strip()
 if r.returncode==0 or r.stdout.strip() in ['enabled','static']:subprocess.run(['systemctl','disable','--now',unit],capture_output=True,text=True)
print(json.dumps({'arm':arm,'workspace':str(new),'source_calibration':str(source),'readiness_error':commissioning.readiness_error(sp,candidate),'preserved_count':len(preserved),'baseline_sha256':manifest['sha256'],'auxiliary_prior':aux,'backup':str(backup),'motion_commanded':False}))
'''.replace('PAYLOAD',ascii(payload))
def stage(a):
 try:
  result=remote(a,code,timeout=75,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(a+'-staged.json')).write_text(json.dumps(result,indent=2));return result
 except Exception as e:return {'arm':a,'error':str(e)}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for r in pool.map(stage,['arm-003','arm-004','arm-008','arm-009']):print(json.dumps(r),flush=True)
