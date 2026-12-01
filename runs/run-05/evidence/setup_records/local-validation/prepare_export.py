from pathlib import Path
import json,sys
ROOT=Path('C:/dev/ArmFarm_init');base=ROOT/'validation/repeat3-sorting-20261119';main=ROOT/'validation/repeat5-relaunch-20261120';aux=ROOT/'validation/repeat5-verification-archive-20261120';aux.mkdir(exist_ok=True)
package='C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-20-repeat5-raw'
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
for out,rid,dest in [(main,'8a4647ca-11c9-4f6f-85a9-7b0354d89394',package),(aux,'8a81c106-1115-4339-bf10-8fc6af2a313f',package+'/verification_attempt')]:
 Path(dest).mkdir(parents=True,exist_ok=True)
 code="from server.store import Store\nfrom pens.store import Pens\nc=json.loads(Path('/etc/armfarm-server/config.json').read_text());s=Store(c.get('dsn','dbname=armfarm'));p=Pens(s);rid="+repr(rid)+"\nr=p.run(rid)\nassert r['state'] in ('stopped','failed','completed')\nwith s.connect() as db:eps=db.execute('SELECT * FROM pen_episode_links WHERE pen_run_id=%s ORDER BY arm,episode_id',(rid,)).fetchall()\nprint(json.dumps({'run_id':rid,'state':r['state'],'started_at':r['started_at'],'finished_at':r['finished_at'],'episodes':eps},default=str))"
 d=json.loads(run(code));(out/'raw-inventory.json').write_text(json.dumps(d,indent=2));print(rid,d['state'],len(d['episodes']))
 for name in ('package_inventory.py','collect_raw_package.py','index_raw_package.py','finalize_raw_package.py','export_sources.py'):
  s=(base/name).read_text(encoding='utf-8').replace('0eb4265e-e3c7-4975-988a-55c9e924c731',rid).replace('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw',dest)
  if name=='package_inventory.py' and out==aux:
   s=s.replace("for parent,dirs,files in os.walk(root):", "import itertools\nfor parent,dirs,files in itertools.chain(os.walk(root),os.walk('/var/backups/armfarm-repeat5-relaunch-20261120')):")
  (out/name).write_text(s,encoding='utf-8')
