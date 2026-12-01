import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'))
from remote_action import run
code='''from pens.codex_provider import Access
result=[]
for arm in ('arm-003','arm-004','arm-008','arm-009'):
 a=Access('/var/lib/armfarm-server/pens/codex-access/'+arm+'.json','gpt-6-astra')
 try:
  value=a.fetch()
  result.append({'arm':arm,'token_available':bool(value.get('accessToken')),'epoch':a.epoch})
 except Exception as e:
  result.append({'arm':arm,'error':type(e).__name__,'http_code':getattr(e,'code',None)})
print(json.dumps(result))
'''
print(run(code))
