"""Launch the prepared repeat, with Pi-local timelapse already recording."""
import concurrent.futures,importlib.util,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/astra-pens-20261118')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from remote_action import run,gateway
from rental.guest_remote import remote
spec=importlib.util.spec_from_file_location('soccer_remote',ROOT/'validation/soccer-timelapse-20261119/remote.py');soccer=importlib.util.module_from_spec(spec);spec.loader.exec_module(soccer)
assert not (OUT/'run.json').exists(),'A launch already exists'
pen=json.loads((OUT/'pen.json').read_text())
subprocess.run([sys.executable,str(OUT/'final_check.py')],check=True)
check="from server.store import Store\nfrom pens.store import Pens\nc=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))\nassert not p.active_runs()\nprint(json.dumps({'idle':True}))"
print(run(check),flush=True)
print(gateway("import subprocess,json;subprocess.run(['systemctl','stop','armfarm-pen-worker'],check=True);print(json.dumps({'worker':'stopped during preparation'}))"),flush=True)
data=None
try:
 code=check.rsplit('print(',1)[0]+"\nrid=p.start("+repr(pen['pen_id'])+","+repr(pen['revision'])+",'operator: repeat 6; clarified sorting prompt; fresh workspaces; Pi timelapse; database-independent live control')\nprint(json.dumps({'run_id':rid}))"
 data=json.loads(run(code));data.update(pen_id=pen['pen_id'],config=pen['config']);(OUT/'run.json').write_text(json.dumps(data,indent=2))
 def prepare(a):
  arm=a['arms'][0];expected=json.loads((OUT/(arm+'-inventory.json')).read_text())['expected']
  code="import sys,json\nfrom pathlib import Path\nsys.path.insert(0,'/opt/armfarm')\nfrom pens.station import paths,prepare\nfrom runner.reset_agent import inventory\nfolder,unit=paths("+repr({'run':data['run_id'],'agent':a['id']})+")\nassert not folder.exists()\nprepare(folder);files=inventory(folder)\nassert {n:v['sha256'] for n,v in files.items()}=="+repr(expected)+"\nprint(json.dumps({'arm':"+repr(arm)+",'workspace':str(folder),'files':files,'fresh':True}))"
  result=remote(arm,code,timeout=60,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(arm+'-fresh-workspace.json')).write_text(json.dumps(result,indent=2));return arm
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:print(json.dumps({'fresh_workspaces':list(pool.map(prepare,pen['config']['agents']))}),flush=True)
 rid=data['run_id']
 code="import json,subprocess,time,urllib.request\nfrom pathlib import Path\nname="+repr(rid)+"\nassert json.load(urllib.request.urlopen('http://127.0.0.1:8098/status'))['live']\nsubprocess.run(['systemctl','start','arm-experiment-timelapse@'+name],check=True)\np=Path('/home/pi/arm-experiment-camera/recordings')/name/'recording.json'\nfor i in range(15):\n if p.exists():\n  d=json.loads(p.read_text())\n  if d.get('frames',0)>=2:break\n time.sleep(1)\nassert d.get('frames',0)>=2,d\nprint(json.dumps(d))"
 recording=soccer.remote(code,timeout=35);(OUT/'timelapse-start.json').write_text(json.dumps(recording,indent=2));print(json.dumps({'timelapse':recording}),flush=True)
except Exception:
 if data:
  print(run(check.rsplit('assert not p.active_runs()',1)[0]+"p.stop("+repr(data['run_id'])+",'operator: next run preparation failed')\nprint(json.dumps({'stopped':True}))"),flush=True)
 raise
finally:
 print(gateway("import subprocess,json;subprocess.run(['systemctl','start','armfarm-pen-worker'],check=True);print(json.dumps({'worker':'active'}))"),flush=True)
print(json.dumps({'run_id':data['run_id'],'url':'https://armfarm-dashboard.tail00b78d.ts.net/pens?run='+data['run_id']}))
