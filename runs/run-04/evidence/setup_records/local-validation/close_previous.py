import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
code='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());s=Store(c.get('dsn','dbname=armfarm'));p=Pens(s)
rid='0eb4265e-e3c7-4975-988a-55c9e924c731';r=p.run(rid)
with s.connect() as db:
 states=db.execute("SELECT DISTINCT ON(agent_id) agent_id::text,data FROM pen_events WHERE run_id=%s AND type='agent.state' ORDER BY agent_id,id DESC",(rid,)).fetchall()
assert len(states)==4 and all(x['data']['state']=='waiting_for_message' for x in states),states
assert r['state']=='running'
p.stop(rid,'operator: agents finished; user requested preparation for next run; preserve all previous-run data')
print(json.dumps({'run_id':rid,'state':p.run(rid)['state'],'agent_states_before_close':states},default=str))
'''
d=json.loads(run(code));(OUT/'previous-run-close.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
