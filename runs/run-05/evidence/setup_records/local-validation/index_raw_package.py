import json,hashlib,shutil
from pathlib import Path
from datetime import datetime,timezone,timedelta

P=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-20-repeat5-raw')
O=Path(__file__).parent
events=[json.loads(s) for s in (P/'records/events.jsonl').read_text(encoding='utf-8').splitlines()]
run=json.loads((P/'records/run.json').read_text(encoding='utf-8'))
agents={a['id']:a for a in run['manifest']['config']['agents']}
CST=timezone(timedelta(hours=-6))
def local(s):return datetime.fromisoformat(s).astimezone(CST)
def jsonfile(path,value):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,ensure_ascii=False,default=str,indent=2),encoding='utf-8')
def lines(path,rows):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(''.join(json.dumps(r,ensure_ascii=False,default=str)+'\n' for r in rows),encoding='utf-8')
chat=sorted([e for e in events if e['type']=='board.posted'],key=lambda e:(e['occurred_at'],e['id']))
lines(P/'chat/group-chat.jsonl',chat)
(P/'chat/group-chat.txt').write_text('\n\n'.join(f"[{local(e['occurred_at']).isoformat()}] {agents.get(e['agent_id'],{}).get('name','Operator')} -> Everyone\n{e['data']['text']}" for e in chat)+'\n',encoding='utf-8')
for aid,agent in agents.items():
 arm=agent['arms'][0];rows=[e for e in events if e['agent_id']==aid]
 lines(P/'agent_records'/arm/'events.jsonl',rows)
 messages=[]
 for e in rows:
  if e['type']=='turn.started':messages.append(f"[{local(e['occurred_at']).isoformat()}] turn.started\n{e['data']['prompt']}")
  if e['type']=='provider.event':
   r=e['data'].get('record',{})
   if r.get('type')=='assistant':
    text='\n'.join(b['text'] for b in r.get('message',{}).get('content',[]) if b.get('type')=='text')
    messages.append(f"[{local(e['occurred_at']).isoformat()}] assistant\n{text}")
 (P/'agent_records'/arm/'assistant-messages.txt').write_text('\n\n'.join(messages)+'\n',encoding='utf-8')
starts={e['data']['operation']:e for e in events if e['type']=='tool.started'}
photos=[];selected=[]
starttime=local(run['started_at'])
endtime=local(run['finished_at'] or events[-1]['occurred_at'])
for e in events:
 d=e['data'];result=d.get('result',{})
 if e['type']!='tool.finished' or d.get('name')!='arm_observe' or 'image_sha256' not in result:continue
 aid=e['agent_id'];op=d['operation'];arm=agents[aid]['arms'][0];meta=result.get('metadata') or {}
 path=P/'gateway'/aid/'workspace'/(op+'.jpg')
 assert path.exists(),str(path)
 actual=hashlib.sha256(path.read_bytes()).hexdigest();assert actual==result['image_sha256'],str(path)
 at=local(e['occurred_at']);camera=meta.get('cam') or starts.get(op,{}).get('data',{}).get('arguments',{}).get('role','camera')
 row={'event_id':e['id'],'operation':op,'agent_id':aid,'arm':arm,'camera':camera,'occurred_at':e['occurred_at'],'timestamp_central':at.isoformat(),'metadata':meta,'path':path.relative_to(P).as_posix(),'sha256':actual}
 photos.append(row)
 groups=[]
 if at<=starttime+timedelta(minutes=3):groups.append('initial_observations')
 if False:groups.append('arm-008_survey')
 if at>=endtime-timedelta(minutes=50):groups.append('final_observations')
 if d.get('source')=='outcome_capture':groups.append('reported_outcomes')
 for group in groups:
  name=at.strftime('%Y%m%dT%H%M%S')+'_'+arm+'_'+camera+'_'+op+'.jpg'
  dest=P/'key_photos'/group/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
  jsonfile(dest.with_suffix('.json'),e)
  selected.append({'group':group,'path':dest.relative_to(P).as_posix(),'source_path':row['path'],'event_id':e['id'],'sha256':actual})
lines(P/'indexes/photos.jsonl',photos);lines(P/'indexes/key_photos.jsonl',selected)
lines(P/'indexes/tool_calls.jsonl',[e for e in events if e['type'] in ('tool.started','tool.finished','tool.failed')])
lines(P/'indexes/agent_reported_outcomes.jsonl',[e for e in events if e['type']=='attempt.reported'])
lines(P/'indexes/host_samples.jsonl',[e for e in events if e['type']=='host.sample'])
lines(P/'indexes/token_usage.jsonl',[e for e in events if e['type']=='agent.usage'])
lines(P/'indexes/lifecycle.jsonl',[e for e in events if e['type'].startswith('run.')])
for name in ('duration-deployment.json','run.json','final-check.json'):
 src=O/name
 if src.exists():
  dest=P/'operational_change_records'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
jsonfile(P/'indexes/participants.json',list(agents.values()))
print(json.dumps({'events':len(events),'chat_posts':len(chat),'observation_images':len(photos),'key_photos':len(selected),'survey_images':sum(s['group']=='arm-008_survey' for s in selected)}))
