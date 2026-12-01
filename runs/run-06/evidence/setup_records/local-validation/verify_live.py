import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
rid=json.loads((OUT/'run.json').read_text())['run_id']
script="import time\nfrom pens.live_bridge import request\nstart=time.monotonic()\ns=request({'action':'snapshot','rid':"+repr(rid)+",'trusted_operator':True})\ns['request_seconds']=time.monotonic()-start\nprint(json.dumps(s,default=str))"
s=json.loads(run(script));(OUT/'live-verification.json').write_text(json.dumps(s,indent=2))
print(json.dumps({'state':s['run']['state'],'request_seconds':s['request_seconds'],'archive':s['archive'],'events':len(s['events']),'posts':sum(e['type']=='board.posted' for e in s['events']),'tool_results':[{k:e['data'].get(k) for k in ('name','seconds')} for e in s['events'] if e['type'] in ('tool.finished','tool.failed')][-8:]}))
