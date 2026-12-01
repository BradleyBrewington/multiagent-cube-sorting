import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent/'failed-launch-59856e89-aeee-4f8f-b2aa-b0ebb0fb6aac'
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'))
from remote_action import run
code='''from server.store import Store
from pens.store import Pens
c=json.loads(Path('/etc/armfarm-server/config.json').read_text());s=Store(c.get('dsn','dbname=armfarm'));p=Pens(s)
rid='59856e89-aeee-4f8f-b2aa-b0ebb0fb6aac'
with s.connect() as db:
 events=db.execute('SELECT * FROM pen_events WHERE run_id=%s ORDER BY id',(rid,)).fetchall()
print(json.dumps({'run':p.run(rid),'events':events},default=str))
'''
data=json.loads(run(code));(OUT/'raw-record.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'events':len(data['events']),'path':str(OUT/'raw-record.json')}))
