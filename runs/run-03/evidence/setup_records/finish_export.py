"""Finalize this run's raw archive after its existing lifecycle ends."""
import json,shutil,subprocess,sys,time,traceback
from datetime import datetime,timezone
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT.parents[1]
P=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw')
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
RID=json.loads((OUT/'run.json').read_text())['run_id']
STATUS=OUT/'archive-job-status.json'
def status(phase,**extra):
 value={'phase':phase,'run_id':RID,'at_utc':datetime.now(timezone.utc).isoformat(),**extra}
 temp=STATUS.with_suffix('.tmp');temp.write_text(json.dumps(value,indent=2));temp.replace(STATUS)
 print(json.dumps(value),flush=True)
def task(name):
 status(name);subprocess.run([sys.executable,str(OUT/name)],cwd=ROOT,check=True)
def copy_setup():
 for path in OUT.iterdir():
  if path.is_file() and path.suffix in ('.json','.py') and path.name not in ('status.json','archive-job-status.json'):
   dest=P/'setup_records'/path.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(path,dest)
 for category in ('observations','failed-launch-59856e89-aeee-4f8f-b2aa-b0ebb0fb6aac'):
  src=OUT/category
  if src.exists():shutil.copytree(src,P/'setup_records'/category,dirs_exist_ok=True)
 contracts=ROOT/'validation/tool-contracts-20261119'
 for name in ('verification.json','gateway-deployment.json','arm-003-deployment.json','arm-004-deployment.json','arm-008-deployment.json','arm-009-deployment.json'):
  src=contracts/name
  if src.exists():
   dest=P/'setup_records/tool-contract-deployment'/name;dest.parent.mkdir(exist_ok=True);shutil.copy2(src,dest)
if '--stage-only' in sys.argv:
 copy_setup();status('snapshot_staged');sys.exit()
try:
 while True:
  try:
   code="from server.store import Store\nfrom pens.store import Pens\nc=json.loads(Path('/etc/armfarm-server/config.json').read_text());p=Pens(Store(c.get('dsn','dbname=armfarm')));r=p.run("+repr(RID)+")\nprint(json.dumps({'state':r['state'],'finished_at':r['finished_at']},default=str))"
   live=json.loads(run(code));status('waiting_for_run_end',**live)
   if live['state'] in ('completed','stopped','failed'):break
  except Exception as error:status('retrying_run_status',error=str(error))
  time.sleep(30)
 for name in ('prepare_export.py','package_inventory.py','collect_raw_package.py','export_sources.py'):
  for attempt in range(5):
   try:task(name);break
   except Exception:
    if attempt==4:raise
    time.sleep(30)
 copy_setup()
 task('index_raw_package.py');task('finalize_raw_package.py')
 status('complete',archive=str(P.with_suffix('.zip')),manifest=json.loads((P/'package_manifest.json').read_text()))
except Exception as error:
 status('failed',error=str(error));traceback.print_exc();raise
