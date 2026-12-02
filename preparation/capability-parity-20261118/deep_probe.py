import sys,json,socket,subprocess,hashlib,os,time
from pathlib import Path
sys.dont_write_bytecode=True
root=Path('/var/lib/armfarm/stations/armfarm');c=json.loads((root/'settings.json').read_text());w=root/c['workspace'];base=Path('/opt/armfarm/reset-baseline');out={}
names=['robot.py','robot_resources.py','robot_planning.py','robot_geometry.py','robot_collision.py','robot_camera.py','robot_motion.py','connection.json','README.md','TOOLS.md','tools/ik.py','tools/fk.py','tools/provenance.json','calibration/ready.json','robot_geometry.json','calibration-evidence.json','jaw-axis-evidence.json','config/motors/'+c['designation']+'.json']
out['files']={str(p):p.read_text(errors='replace') for directory in [w,base] for n in names if (p:=directory/n).is_file() and p.stat().st_size<250000}
out['policy']=json.loads((root/'reset-policy.json').read_text()) if (root/'reset-policy.json').exists() else None
sys.path.insert(0,'/opt/armfarm')
from runner import reset_agent,commissioning
for label,call in [('baseline',lambda:reset_agent.baseline(base)),('preserved',lambda:reset_agent.preserved(root/'settings.json',c)),('readiness',lambda:commissioning.readiness_error(root/'settings.json',c))]:
 try:out[label]=call()
 except Exception as e:out[label]={'error':str(e)}
try:
 with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
  s.settimeout(4);s.connect('/run/armfarm-recording-armfarm/control.sock');s.sendall(b'{"op":"status"}\n');out['recorder']=json.loads(s.makefile('rb').readline())
except Exception as e:out['recorder']={'error':str(e)}
def cmd(args):
 try:
  r=subprocess.run(args,text=True,capture_output=True,timeout=12);return {'code':r.returncode,'out':r.stdout[-16000:],'err':r.stderr[-2000:]}
 except Exception as e:return {'error':str(e)}
out['pen_paths']=cmd(['find','/opt','-maxdepth','4','-path','*/pens/station.py'])
out['service_definitions']=cmd(['systemctl','cat','armfarm-camera@armfarm','armfarm-recording@armfarm','armfarm-placement','armfarm-benchmark-sync'])
out['auxiliary_errors']=cmd(['journalctl','-u','armfarm-placement','-u','armfarm-benchmark-sync','--no-pager','-n','25'])
out['runtime']=cmd(['sh','-c','command -v bwrap; ls -la /run/armfarm-recording-armfarm /dev/shm/so101_camd 2>/dev/null'])
print(json.dumps(out))
