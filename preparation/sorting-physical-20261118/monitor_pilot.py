import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/availability-20261105'));from ops import gateway
rid=json.loads((OUT/'physical-pilot-run.json').read_text())['run_id']
script='''import json,psycopg
from pathlib import Path
c=json.loads(Path('/etc/armfarm-server/config.json').read_text())
with psycopg.connect(c.get('dsn','dbname=armfarm')) as db:
 rid=RID
 row=db.execute('select state,error from pen_runs where id=%s',(rid,)).fetchone()
 events=db.execute("select agent_id::text,type,data from pen_events where run_id=%s and type in ('agent.state','tool.failed','run.failed','turn.finished','agent.finished','agent.error','agent.exited') order by id desc limit 30",(rid,)).fetchall()
 counts=db.execute('select type,count(*) from pen_events where run_id=%s group by type order by type',(rid,)).fetchall()
 tools=db.execute("select agent_id::text,data->>'name',count(*) from pen_events where run_id=%s and type='tool.finished' group by agent_id,data->>'name'",(rid,)).fetchall()
 evidence=db.execute("select agent_id::text,type,data from pen_events where run_id=%s and (type='tool.failed' or (type='tool.finished' and data->>'name' in ('arm_execute','claim_arm','release_arm','arm_status')) or (type='provider.event' and data->'record'->>'type'='result')) order by id",(rid,)).fetchall()
 print(json.dumps({'state':row[0],'error':row[1],'events':events,'counts':counts,'tools':tools,'evidence':evidence}))
'''.replace('RID',repr(rid))
code="import subprocess,json;p=subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',"+ascii(script)+"],capture_output=True,text=True,timeout=20);print(json.dumps({'exit':p.returncode,'out':p.stdout,'err':p.stderr}))"
r=gateway(code);assert r['exit']==0,r
d=json.loads(r['out']);(OUT/'physical-pilot-status.json').write_text(json.dumps(d,indent=2));print(json.dumps({k:v for k,v in d.items() if k not in ('events','evidence')}))
for aid,kind,data in d['evidence']:
 if kind=='tool.failed':print('FAILED',aid,json.dumps(data))
 if kind=='provider.event':print('RESULT',aid,json.dumps(data['record'].get('result')))
