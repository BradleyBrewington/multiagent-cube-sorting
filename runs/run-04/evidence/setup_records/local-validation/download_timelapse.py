import hashlib,json,subprocess
from pathlib import Path
ROOT=Path('C:/dev/ArmFarm_init'); src=ROOT/'validation/repeat4-sorting-20261119'
m=json.loads((src/'timelapse-inventory.json').read_text())
dest=Path('C:/Users/bmbre/Downloads/ArmFarm-repeat4-2026-11-19');dest.mkdir(exist_ok=True)
base=['ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','HostKeyAlias=soccer-pi.local','-o','ConnectTimeout=10','-o','ProxyCommand=ssh -F C:/dev/ArmFarm_init/.armfarm/remote-inspect-ssh.conf -W %h:%p protopi4','pi@soccer-pi.local']
for item in m['files']:
 p=dest/item['name']
 if not p.exists() or p.stat().st_size!=item['bytes'] or hashlib.file_digest(p.open('rb'),'sha256').hexdigest()!=item['sha256']:
  tmp=p.with_suffix(p.suffix+'.partial')
  with tmp.open('wb') as f:
   proc=subprocess.run(base+['cat '+m['folder']+'/'+item['name']],stdout=f,stderr=subprocess.PIPE,timeout=900)
  if proc.returncode:raise RuntimeError(proc.stderr.decode())
  assert tmp.stat().st_size==item['bytes']
  assert hashlib.file_digest(tmp.open('rb'),'sha256').hexdigest()==item['sha256']
  tmp.replace(p)
 print('Verified',p,flush=True)
(dest/'timelapse-inventory.json').write_text(json.dumps(m,indent=2))
s=json.loads((src/'status.json').read_text())
names={'04cf7625':'Arm 004','3ea71ae7':'Arm 003','3f1c900a':'Arm 008','76ea6a5d':'Arm 009'}
(dest/'group-chat.txt').write_text('\n\n'.join(x['occurred_at']+' '+names.get(x['agent_id'][:8],x['agent_id'])+'\n'+x['data']['text'] for x in s['posts']),encoding='utf-8')
(dest/'run-status.json').write_text(json.dumps(s,indent=2),encoding='utf-8')
