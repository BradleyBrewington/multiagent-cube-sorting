import concurrent.futures,json,os,base64,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
sys.path.insert(0,str(ROOT))
from rental.guest_remote import remote
code='''import sys,json,uuid,time
sys.path.insert(0,'/opt/armfarm');from pens.station import operate,preflight
p=preflight();s=operate({'action':'status'});req={'run':str(uuid.uuid4()),'agent':str(uuid.uuid4())}
print(json.dumps({'preflight':p,'status':s,'captured_at':time.time(),'images':{r:operate(dict(req,action='observe',role=r)) for r in ['top','wrist']}}))
'''
def go(a):
 try:
  v=remote(a,code,timeout=35,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
  archive=OUT/'observations'/(a+'-'+str(int(v['captured_at']*1000)));archive.mkdir(parents=True)
  for role,im in v.pop('images').items():
   raw=base64.b64decode(im['image']);(OUT/(a+'-'+role+'.jpg')).write_bytes(raw);(archive/(role+'.jpg')).write_bytes(raw)
  (archive/'status.json').write_text(json.dumps(v,indent=2))
  (OUT/(a+'-latest.json')).write_text(json.dumps(v,indent=2));return a,v['status']
 except Exception as e:return a,{'error':str(e)}
arms=sys.argv[1:] or ['arm-003','arm-004','arm-008','arm-009']
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:print(json.dumps(dict(p.map(go,arms))))
