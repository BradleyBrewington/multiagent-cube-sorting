import json
from pathlib import Path
P=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw/episodes/arm-008/20261119T175448-1441030c')
events=[json.loads(x) for x in (P/'commands.jsonl').read_text().splitlines()]
writes=[]
for e in events:
 if not e.get('tx'):continue
 b=bytes.fromhex(e['tx']);ins=b[4];params=b[5:-1]
 if ins==131 and params[0]==42:
  n=params[1]
  for i in range(2,len(params),n+1):
   if params[i]==1:writes.append({'t':e['t_mono'],'raw_goal':int.from_bytes(params[i+1:i+3],'little'),'packet':e['tx']})
 elif ins==3 and b[2]==1 and params[0]==42:writes.append({'t':e['t_mono'],'raw_goal':int.from_bytes(params[1:3],'little'),'packet':e['tx']})
bad=[x for x in writes if not 921<=x['raw_goal']<=3050]
frames=[json.loads(x) for x in (P/'frames.jsonl').read_text().splitlines()]
out={'writes':len(writes),'raw_min':min(x['raw_goal'] for x in writes),'raw_max':max(x['raw_goal'] for x in writes),'bad_writes':bad,'last_writes':writes[-8:],'frame_keys':list(frames[0])}
if bad:
 t=bad[0]['t'];out['before_bad']=[e for e in events if t-.4<=e['t_mono']<=t+.1]
Path(__file__).with_name('packet-audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
