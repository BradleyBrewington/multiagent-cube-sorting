import os,sys,json,socket,subprocess,hashlib,time,stat
from pathlib import Path

ROOT=Path('/var/lib/armfarm/stations/armfarm')
def cmd(args,timeout=15):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
        return {'code':p.returncode,'out':p.stdout[-18000:],'err':p.stderr[-2000:]}
    except Exception as e:return {'error':str(e)}
def info(p):
    p=Path(p)
    if not p.exists():return {'missing':True}
    s=p.stat();r={'size':s.st_size,'mode':oct(stat.S_IMODE(s.st_mode)),'uid':s.st_uid,'gid':s.st_gid,'mtime':s.st_mtime}
    if p.is_file() and s.st_size<2000000:r['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    return r
def readjson(p):
    try:return json.loads(Path(p).read_text())
    except Exception as e:return {'error':str(e)}
c=readjson(ROOT/'settings.json');w=ROOT/c.get('workspace','workspace')
out={'hostname':socket.gethostname(),'time':time.time(),'model':Path('/proc/device-tree/model').read_text().strip('\0'),'os':Path('/etc/os-release').read_text(),'kernel':cmd(['uname','-a']),'uptime':Path('/proc/uptime').read_text(),'memory':cmd(['free','-m']),'disk':cmd(['df','-h','/','/var/lib/armfarm','/dev/shm']),'thermal':cmd(['vcgencmd','get_throttled']),'temperature':cmd(['vcgencmd','measure_temp']),'settings_metadata':info(ROOT/'settings.json'),'settings':{k:c.get(k) for k in ['designation','workspace','assets','recording','cameras','calibration','reset','commissioning']},'workspace':str(w)}
out['devices']=cmd(['sh','-c','ls -l /dev/serial/by-id /dev/v4l/by-id 2>/dev/null'])
out['services']=cmd(['systemctl','list-units','--all','--no-pager','--plain','armfarm*'])
out['locks']=cmd(['lslocks','-o','COMMAND,PID,PATH'])
out['runtime_metadata']={str(p):info(p) for p in [Path('/run/armfarm-recording-armfarm/agent.sock'),Path('/run/armfarm-recording-armfarm/control.sock'),Path('/dev/shm/so101_camd'),ROOT/'state/PAUSED']}
out['code']={str(p):info(p) for p in [Path('/opt/armfarm')/x for x in ['pens/station.py','runner/station_config.py','runner/reset_agent.py','runner/commissioning.py','recording/daemon.py','rental/home_motion.py']]}
out['workspace_files']={str(p.relative_to(w)):info(p) for p in w.rglob('*') if p.is_file() and len(p.relative_to(w).parts)<=3 and '.git' not in p.parts and '__pycache__' not in p.parts and p.suffix in ['.py','.md','.json','.urdf','.toml']}
out['baseline_manifest']=readjson('/opt/armfarm/reset-baseline/manifest.json')
out['baseline_files']={str(p.relative_to('/opt/armfarm/reset-baseline')):info(p) for p in Path('/opt/armfarm/reset-baseline').rglob('*') if p.is_file() and '__pycache__' not in p.parts}
out['guides']={str(p):p.read_text(errors='replace')[:22000] for p in [w/'AGENTS.md',w/'TOOLS.md',w/'RESET_REVIEW.md',Path('/opt/armfarm/reset-baseline/TOOLS.md'),Path('/opt/armfarm/reset-baseline/AGENTS.md')] if p.exists()}
out['assets_json']={str(p.relative_to(w)):readjson(p) for p in w.glob('*.json') if p.stat().st_size<1000000}
probe="""import sys,json,importlib,importlib.metadata as m
out={'python':sys.version,'executable':sys.executable,'packages':{},'imports':{}}
for n in ['numpy','scipy','opencv-python','opencv-python-headless','placo','pin','lerobot','feetech-servo-sdk','pyserial','torch','mcp','livekit']:
 try:out['packages'][n]=m.version(n)
 except m.PackageNotFoundError:pass
for n in ['numpy','scipy','cv2','placo','lerobot','serial']:
 try:
  mod=importlib.import_module(n);out['imports'][n]={'ok':True,'aruco':hasattr(mod,'aruco')} if n=='cv2' else {'ok':True}
 except Exception as e:out['imports'][n]={'ok':False,'error':str(e)}
print(json.dumps(out))
"""
out['environments']={p:cmd(['sudo','-u','armfarm',p,'-c',probe],40) for p in ['/opt/armfarm/venv/bin/python','/opt/armfarm/ik-venv/bin/python']}
import urllib.request
try:
    out['camera_health']=json.load(urllib.request.urlopen('http://127.0.0.1:9010/health',timeout=4))
except Exception as e:out['camera_health']={'error':str(e)}
out['recent_errors']=cmd(['journalctl','-u','armfarm-camera@armfarm','-u','armfarm-recording@armfarm','-u','armfarm-rental-live-video','--since','-10 minutes','--no-pager','-p','warning','-n','30'])
print(json.dumps(out))
