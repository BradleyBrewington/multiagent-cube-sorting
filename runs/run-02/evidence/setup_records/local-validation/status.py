import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
rid=json.loads((OUT/'run.json').read_text())['run_id']
script='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());store=Store(c.get('dsn','dbname=armfarm'));p=Pens(store);rid=RID;r=p.run(rid)
with store.connect() as db:
 starts=db.execute("SELECT agent_id::text,data FROM pen_events WHERE run_id=%s AND type='turn.started' AND data->>'number'='1' ORDER BY agent_id",(rid,)).fetchall()
 assert len(starts)==4 and all(x['data']['prompt']==r['manifest']['config']['task'] and x['data']['model']=='gpt-6-astra' and x['data']['effort']=='high' for x in starts),'Initial prompts do not match repeat configuration'
 counts=db.execute('SELECT agent_id::text,type,count(*) n FROM pen_events WHERE run_id=%s GROUP BY agent_id,type ORDER BY agent_id,type',(rid,)).fetchall()
 errors=db.execute("SELECT agent_id::text,type,data FROM pen_events WHERE run_id=%s AND type IN ('run.failed','agent.error','agent.exited','tool.failed') ORDER BY id",(rid,)).fetchall()
 states=db.execute("SELECT DISTINCT ON(agent_id) agent_id::text,type,data FROM pen_events WHERE run_id=%s AND type='agent.state' ORDER BY agent_id,id DESC",(rid,)).fetchall()
 posts=db.execute("SELECT agent_id::text,occurred_at,data FROM pen_events WHERE run_id=%s AND type='board.posted' ORDER BY id",(rid,)).fetchall()
print(json.dumps({'run_id':rid,'state':r['state'],'error':r['error'],'started_at':r['started_at'],'deadline':r['deadline'],'initial_prompts_verified':True,'initial_turns':starts,'counts':counts,'errors':errors,'agent_states':states,'posts':posts},default=str))
'''.replace('RID',repr(rid))
data=json.loads(run(script));(OUT/'status.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))
