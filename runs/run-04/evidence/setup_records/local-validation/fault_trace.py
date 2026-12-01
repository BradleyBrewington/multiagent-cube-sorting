import json
from pathlib import Path
P=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw')
events=[json.loads(x) for x in (P/'agent_records/arm-008/events.jsonl').read_text().splitlines()]
rows=[]
for e in events:
 if e['type']=='tool.started' and e['data']['name']=='arm_execute':
  d=e['data'];op=d['operation'];f=P/'workspaces/arm-008/787b29ff-eb6c-4b5b-8a07-77c945bf0505'/(op+'.py');receipt=f.with_suffix('.receipt.json')
  if f.exists():rows.append({'at':e['occurred_at'],'operation':op,'code':f.read_text(),'receipt':json.loads(receipt.read_text()) if receipt.exists() else None})
Path(__file__).with_name('fault-trace.json').write_text(json.dumps(rows[-6:],indent=2))
for row in rows[-5:]:
 print(json.dumps({'at':row['at'],'operation':row['operation'],'code':row['code'],'output':(row['receipt'] or {}).get('output','')[-1600:]}))
