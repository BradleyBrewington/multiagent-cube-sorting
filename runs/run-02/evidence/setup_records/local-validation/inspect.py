import base64,concurrent.futures,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/astra-pens-20261118')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
from remote_action import run
old=json.loads((ROOT/'validation/astra-pens-20261118/group-run.json').read_text())
script='''import json,sys,hashlib,struct,base64,time
from pathlib import Path
sys.path[:0]=['/opt/armfarm','/opt/armfarm-server','/opt/armfarm-storage']
from runner import reset_agent
root=Path('/var/lib/armfarm/stations/armfarm');c=json.loads((root/'settings.json').read_text())
b=reset_agent.baseline();k=reset_agent.preserved(root/'settings.json',c);expected={**b['files'],**k}
w=root/'pen-workspaces'/RID/AID
actual=reset_agent.inventory(w)
added={n:v for n,v in actual.items() if n not in expected}
modified={n:{'actual':v,'expected':expected[n]} for n,v in actual.items() if n in expected and v.get('sha256')!=expected[n]}
photos={}
for role in ('top','wrist'):
 raw=(Path('/dev/shm/so101_camd')/(role+'.frame')).read_bytes();length=struct.unpack('<I',raw[4:8])[0];meta=json.loads(raw[8:8+length]);assert time.monotonic()-meta['t_mono']<1
 photos[role]={'metadata':meta,'image':base64.b64encode(raw[8+length:]).decode()}
print(json.dumps({'arm':c['designation'],'configured_workspace':c['workspace'],'expected':expected,'baseline':b,'added':added,'modified':modified,'missing':sorted(set(expected)-set(actual)),'photos':photos,'old_workspace':str(w),'paused':(root/'state/PAUSED').exists()}))
'''
def check(a):
 arm=a['arms'][0]
 data=remote(arm,script.replace('RID',repr(old['run_id'])).replace('AID',repr(a['id'])),timeout=100,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
 for role,v in data['photos'].items(): (OUT/(arm+'-'+role+'.jpg')).write_bytes(base64.b64decode(v.pop('image')))
 (OUT/(arm+'-inventory.json')).write_text(json.dumps(data,indent=2))
 return {k:data[k] for k in ('arm','paused','modified','missing')}|{'added':len(data['added']),'baseline_files':len(data['expected'])}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for result in pool.map(check,old['config']['agents']):print(json.dumps(result),flush=True)
data=json.loads(run('''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))
print(json.dumps({'active':[{'id':str(r['id']),'state':r['state'],'arms':r['manifest']['config']['arms']} for r in p.active_runs()],'old':p.run('67267e7b-8de7-49ee-b66e-2df28ec0558c')['state'],'shared_area':json.loads(Path('/var/lib/armfarm-server/pens/shared-areas/sorting-table.json').read_text())}))'''))
(OUT/'gateway-state.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))
