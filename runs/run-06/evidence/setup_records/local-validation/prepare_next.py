import concurrent.futures,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/astra-pens-20261118')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from remote_action import run
from rental.guest_remote import remote
assert not (OUT/'pen.json').exists()
code='''import copy,uuid
from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))
assert not p.active_runs()
previous=p.run('8a4647ca-11c9-4f6f-85a9-7b0354d89394');assert previous['state']=='stopped'
conf=copy.deepcopy(previous['manifest']['config']);conf.update(name='Astra - sort numbered cubes left to right - repeat 6',repetition=6,duration_minutes=240)
conf['task']='Sort the numbered cubes until they are in order from left to right. No additional feedback or help will be given'
conf['criteria']=conf['task']
conf['task_version']=int(conf.get('task_version',1))+1
for a in conf['agents']:
 a['id']=str(uuid.uuid4());a['task']=conf['task'];a['criteria']=conf['criteria']
assert conf['prompt_mode']=='task_only' and conf['communication_mode']=='group'
assert conf['task']=='Sort the numbered cubes until they are in order from left to right. No additional feedback or help will be given'
saved=p.save({'config':conf})
print(json.dumps({'pen_id':str(saved['id']),'revision':saved['revision'],'config':saved['config'],'run_started':False},default=str))
'''
pen=json.loads(run(code));(OUT/'pen.json').write_text(json.dumps(pen,indent=2))
def stage(agent):
 arm=agent['arms'][0]
 code='''import json,sys
from pathlib import Path
sys.path.insert(0,'/opt/armfarm')
from pens.station import prepare
from runner.reset_agent import baseline,preserved,inventory
root=Path('/var/lib/armfarm/stations/armfarm');c=json.loads((root/'settings.json').read_text());base=baseline()
expected={**base['files'],**preserved(root/'settings.json',c)}
folder=root/'pen-staging'/PEN/AGENT
assert not folder.exists();prepare(folder);actual=inventory(folder)
assert {n:v['sha256'] for n,v in actual.items()}==expected
print(json.dumps({'arm':ARM,'path':str(folder),'expected':expected,'files':actual,'baseline_sha256':base['sha256'],'fresh':True}))
'''.replace('PEN',repr(pen['pen_id'])).replace('AGENT',repr(agent['id'])).replace('ARM',repr(arm))
 d=remote(arm,code,timeout=50,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(arm+'-inventory.json')).write_text(json.dumps(d,indent=2))
 return {'arm':arm,'fresh_files':len(d['files'])}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(stage,pen['config']['agents']))
print(json.dumps({'pen_id':pen['pen_id'],'run_started':False,'workspaces':results}))
