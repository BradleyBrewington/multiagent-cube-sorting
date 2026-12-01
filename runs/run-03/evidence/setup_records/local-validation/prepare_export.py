import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
rid=json.loads((OUT/'run.json').read_text())['run_id']
script='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')));rid=RID
r=p.run(rid)
with p.store.connect() as db:
 eps=db.execute('SELECT * FROM pen_episode_links WHERE pen_run_id=%s ORDER BY arm,episode_id',(rid,)).fetchall()
print(json.dumps({'run_id':rid,'state':r['state'],'started_at':r['started_at'],'finished_at':r['finished_at'],'episodes':eps},default=str))
'''.replace('RID',repr(rid))
d=json.loads(run(script));(OUT/'raw-inventory.json').write_text(json.dumps(d,indent=2));print(json.dumps({k:v for k,v in d.items() if k!='episodes'}|{'episode_links':len(d['episodes'])}))
old=ROOT/'validation/repeat-sorting-20261119'
package='C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw'
for name in ('package_inventory.py','collect_raw_package.py','index_raw_package.py','finalize_raw_package.py','export_sources.py'):
 if (OUT/name).exists():continue
 s=(old/name).read_text(encoding='utf-8').replace('6f0725c6-61ed-43bd-8559-c5729cc4b1a5',rid).replace('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat2-raw',package)
 if name=='export_sources.py':
  s=s.replace("path=backup if backup.exists() else Path('/opt/armfarm-server/pens')/name","path=Path('/opt/armfarm-server/pens')/name")
 (OUT/name).write_text(s,encoding='utf-8')
