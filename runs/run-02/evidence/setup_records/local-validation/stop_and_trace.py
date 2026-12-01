import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
script='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());store=Store(c.get('dsn','dbname=armfarm'));p=Pens(store)
rid='6f0725c6-61ed-43bd-8559-c5729cc4b1a5'
r=p.run(rid)
if r['state'] in ('queued','starting','running'):p.stop(rid,'operator: user requested stop and diagnosis')
print(json.dumps({'state':p.run(rid)['state']}))
'''
print(run(script),flush=True)
script='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());store=Store(c.get('dsn','dbname=armfarm'));p=Pens(store)
rid='6f0725c6-61ed-43bd-8559-c5729cc4b1a5'
with store.connect() as db:
 events=db.execute("SELECT id,agent_id::text,type,occurred_at,data FROM pen_events WHERE run_id=%s AND type <> 'provider.event' ORDER BY id",(rid,)).fetchall()
 r=p.run(rid)
print(json.dumps({'state':r['state'],'finished_at':r['finished_at'],'events':events,'shared_area':json.loads(Path('/var/lib/armfarm-server/pens/shared-areas/sorting-table.json').read_text())},default=str))
'''
d=json.loads(run(script));(OUT/'stopped-trace.json').write_text(json.dumps(d,indent=2));print(json.dumps({k:v for k,v in d.items() if k!='events'}))
