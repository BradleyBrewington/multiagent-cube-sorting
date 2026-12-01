import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
rid=json.loads((OUT/'run.json').read_text())['run_id']
script='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')));rid=RID
r=p.run(rid);assert r['state'] in ('completed','stopped','failed')
with p.store.connect() as db:
 eps=db.execute('SELECT * FROM pen_episode_links WHERE pen_run_id=%s ORDER BY arm,episode_id',(rid,)).fetchall()
print(json.dumps({'run_id':rid,'state':r['state'],'episodes':eps},default=str))
'''.replace('RID',repr(rid))
d=json.loads(run(script));(OUT/'raw-inventory.json').write_text(json.dumps(d,indent=2));print(json.dumps({'run_id':rid,'state':d['state'],'episode_links':len(d['episodes'])}))
old=ROOT/'validation/astra-pens-20261118'
package='C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat2-raw'
for name in ('package_inventory.py','collect_raw_package.py','index_raw_package.py','finalize_raw_package.py'):
 s=(old/name).read_text(encoding='utf-8').replace('67267e7b-8de7-49ee-b66e-2df28ec0558c',rid).replace('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-18-raw',package)
 if name=='index_raw_package.py':
  s=s.replace("if arm=='arm-008' and '2026-11-18T16:42:00'<=at.isoformat()<='2026-11-18T16:45:59-06:00':groups.append('arm-008_survey')","if False:groups.append('arm-008_survey')")
  s=s.replace("if '2026-11-18T18:00:00'<=at.isoformat()<='2026-11-18T18:06:59-06:00':groups.append('final_observations')","if at>=local(run['finished_at'])-timedelta(minutes=50):groups.append('final_observations')")
  s=s.replace("('four-hour-extension.json','writeback-fix/deployment.json','writeback-fix/wal-method.json','writeback-fix/process-verification.json')","('duration-deployment.json','run.json','final-check.json')")
 if name=='finalize_raw_package.py':
  s=s.replace("assert len(photos)==260 and len([e for e in events if e['type']=='board.posted'])==120","assert len(photos)>0 and len([e for e in events if e['type']=='board.posted'])>0")
  s=s.replace("'group_chat_posts':120","'group_chat_posts':len([e for e in events if e['type']=='board.posted'])")
 (OUT/name).write_text(s,encoding='utf-8')
