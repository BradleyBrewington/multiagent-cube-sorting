import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import gateway
rid=json.loads((OUT/'run.json').read_text())['run_id']
code='''import json,time,subprocess,os
from pathlib import Path
rid=RID;result=[]
for home in Path('/tmp').glob('armfarm-provider-*'):
 for p in (home/'.codex/sessions').rglob('*.jsonl'):
  with p.open() as f:
   first=json.loads(f.readline())
  cwd=first.get('payload',{}).get('cwd','')
  if rid not in cwd:continue
  with p.open('rb') as f:
   f.seek(max(0,p.stat().st_size-750000));tail=f.read().decode(errors='replace').splitlines()
  events=[]
  for line in tail:
   try:e=json.loads(line)
   except ValueError:continue
   payload=e.get('payload',{})
   if payload.get('type')=='function_call' and payload.get('name') in ('send_message','report_outcome','arm_execute'):
    events.append({'timestamp':e.get('timestamp'),'tool':payload.get('name'),'arguments':payload.get('arguments','')[:2200]})
   elif payload.get('type')=='agent_message':events.append({'timestamp':e.get('timestamp'),'message':payload.get('message','')[:1500]})
  result.append({'agent':Path(cwd).parent.name,'modified':p.stat().st_mtime,'last_events':events[-8:]})
def command(args):
 try:
  p=subprocess.run(args,capture_output=True,text=True,timeout=8);return p.stdout[-4500:]
 except subprocess.TimeoutExpired:return 'timeout'
print(json.dumps({'sessions':result,'kernel':command(['journalctl','-k','-n','25','--no-pager']), 'database':command(['sudo','-u','postgres','psql','-X','-A','-t','-d','armfarm','-c',"SET statement_timeout='3s'; SELECT json_build_object('state',state,'deadline',deadline,'error',error) FROM pen_runs WHERE id='"+rid+"';"])}))
'''.replace('RID',repr(rid))
d=gateway(code,timeout=50);(OUT/'provider-progress.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
