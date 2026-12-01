import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'))
from remote_action import run
script='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());s=Store(c.get('dsn','dbname=armfarm'));p=Pens(s);rid='e03e6aec-4e4a-4931-9152-f6f1bd10c730'
r=p.run(rid)
with s.connect() as db:
 events=db.execute('SELECT id,agent_id::text,type,data,occurred_at FROM pen_events WHERE run_id=%s ORDER BY id',(rid,)).fetchall()
print(json.dumps({'run':r,'events':events},default=str))
'''
d=json.loads(run(script,timeout=120));dest=Path('C:/Users/bmbre/Downloads/ArmFarm-repeat4-2026-11-19');dest.mkdir(exist_ok=True)
(dest/'run-events.json').write_text(json.dumps(d,indent=2),encoding='utf-8')
print(json.dumps({k:d['run'].get(k) for k in ('state','started_at','finished_at','deadline','error')}));print('Events',len(d['events']))
print('Last events',[(x['occurred_at'],x['type']) for x in d['events'][-15:]])
