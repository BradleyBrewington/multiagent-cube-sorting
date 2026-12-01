import concurrent.futures,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/astra-pens-20261118')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
from remote_action import run,gateway
assert not (OUT/'run.json').exists(),'A repeat has already been queued; inspect it instead'
check='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))
assert not p.active_runs(),'Active run exists'
print(json.dumps({'idle':True}))'''
print(run(check),flush=True)
print(gateway("import subprocess,json;subprocess.run(['systemctl','stop','armfarm-pen-worker'],check=True);print(json.dumps({'worker':'stopped for fresh-workspace preparation'}))",timeout=45),flush=True)
data=None
try:
 data=json.loads(run('''import copy,uuid
from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))
assert not p.active_runs()
old=p.run('6f0725c6-61ed-43bd-8559-c5729cc4b1a5');assert old['state']=='completed'
conf=copy.deepcopy(old['manifest']['config'])
conf.update(name='Astra - move numbered cubes left to right - repeat 3',repetition=3,duration_minutes=240)
for a in conf['agents']:a['id']=str(uuid.uuid4())
assert conf['task']=='Move the numbered cubes in order from left to right. No additional feedback or help will be given'
assert conf['communication_mode']=='group' and conf['prompt_mode']=='task_only'
assert all(a['model']=='gpt-6-astra' and a['effort']=='high' and a['task']==conf['task'] and a['communication'] and not a['database'] and len(a['arms'])==1 for a in conf['agents'])
saved=p.save({'config':conf});rid=p.start(str(saved['id']),saved['revision'],'operator: repeat with fresh workspaces; user reshuffled cubes; updated factual tool contracts and numeric motion feedback')
print(json.dumps({'run_id':rid,'pen_id':str(saved['id']),'config':saved['config']}))'''))
 (OUT/'run.json').write_text(json.dumps(data,indent=2));print(json.dumps({'queued':data['run_id']}),flush=True)
 def prepare(a):
  arm=a['arms'][0];expected=json.loads((OUT/(arm+'-inventory.json')).read_text())['expected']
  script='''import sys,json
from pathlib import Path
sys.path.insert(0,'/opt/armfarm')
from pens.station import paths,prepare,preflight
from runner.reset_agent import inventory
req=REQUEST;folder,unit=paths(req)
assert not folder.exists(),'Fresh workspace must not already exist'
prepare(folder);actual=inventory(folder);expected=EXPECTED
assert {n:v['sha256'] for n,v in actual.items()}==expected,'Fresh workspace differs from updated supplied baseline'
print(json.dumps({'arm':ARM,'workspace':str(folder),'files':actual,'old_run_files_included':False,'identical_to_updated_baseline':True}))
'''.replace('REQUEST',repr({'run':data['run_id'],'agent':a['id']})).replace('EXPECTED',repr(expected)).replace('ARM',repr(arm))
  result=remote(arm,script,timeout=80,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
  (OUT/(arm+'-fresh-workspace.json')).write_text(json.dumps(result,indent=2));return {'arm':arm,'files':len(result['files']),'verified':True}
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for result in pool.map(prepare,data['config']['agents']):print(json.dumps(result),flush=True)
except Exception:
 if data:
  print(run("from server.store import Store\nfrom pens.store import Pens\nc=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')))\np.stop("+repr(data['run_id'])+",'operator: repeat preparation failed')\nprint(json.dumps({'stopped':True}))"),flush=True)
 raise
finally:
 print(gateway("import subprocess,json;subprocess.run(['systemctl','start','armfarm-pen-worker'],check=True);p=subprocess.run(['systemctl','is-active','armfarm-pen-worker'],capture_output=True,text=True,check=True);print(json.dumps({'worker':p.stdout.strip()}))",timeout=45),flush=True)
