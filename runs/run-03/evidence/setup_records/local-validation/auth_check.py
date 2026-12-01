import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'))
from remote_action import gateway
code='''import json,time,subprocess
from pathlib import Path
p=json.loads(Path('/var/lib/armfarm-auth/pool.json').read_text())
print(json.dumps({'now':time.time(),'active':p.get('active'),'automatic':p.get('automatic'),'epoch':p.get('epoch'),'accounts':[{k:a.get(k) for k in ('id','enabled','health','checked_at','models','error','limits','resets_at','blocked_until')} for a in p['accounts']], 'service':subprocess.run(['systemctl','is-active','armfarm-auth'],capture_output=True,text=True).stdout}))
'''
print(json.dumps(gateway(code),indent=2))
