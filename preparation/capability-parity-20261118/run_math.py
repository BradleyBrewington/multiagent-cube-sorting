import sys,os,json,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
source=(OUT/'math_probe.py').read_text()
code='''import subprocess,json
from pathlib import Path
source=SOURCE
c=json.loads(Path('/var/lib/armfarm/stations/armfarm/settings.json').read_text());w='/var/lib/armfarm/stations/armfarm/'+c['workspace'];out=[]
for root in ['/opt/armfarm/reset-baseline',w]:
 for env,mode in [('venv','resources'),('ik-venv','placo')]:
  try:
   p=subprocess.run(['sudo','-u','armfarm','/opt/armfarm/'+env+'/bin/python','-B','-c',source,root,mode],capture_output=True,text=True,timeout=30)
   out.append({'root':root,'environment':env,'code':p.returncode,'result':json.loads(p.stdout) if p.returncode==0 else p.stderr[-1500:]})
  except Exception as e:out.append({'root':root,'environment':env,'error':str(e)})
print(json.dumps(out))
'''.replace('SOURCE',repr(source))
def go(a):
 r=remote(a,code,timeout=145,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(a+'-math.json')).write_text(json.dumps(r,indent=2));return a,r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
 for a,r in p.map(go,['arm-003','arm-004','arm-008','arm-009']):
  print(a,json.dumps([{k:v for k,v in x.items() if k!='result'}|{'tests':{n: {k:v for k,v in t.items() if k!='result'} for n,t in x.get('result',{}).get('tests',{}).items()}} for x in r]),flush=True)
