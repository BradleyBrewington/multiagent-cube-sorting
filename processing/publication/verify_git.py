from pathlib import Path
import json,subprocess,hashlib
R=Path(r'C:\dev\multiagent-cube-sorting');checks=[]
for p in (R/'runs').glob('run-*/agents/*/starting-state/recovery.json'):
 d=json.loads(p.read_text())
 for row in d['recovered']:
  file=p.parent/'files'/row['path'];assert hashlib.sha256(file.read_bytes()).hexdigest()==row['sha256'],file
  checks.append((file.relative_to(R).as_posix(),row['sha256']))
proc=subprocess.Popen(['git','-C',str(R),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for rel,expected in checks:
 proc.stdin.write(('HEAD:'+rel+'\n').encode());proc.stdin.flush();header=proc.stdout.readline().split();assert len(header)==3,header
 data=proc.stdout.read(int(header[2]));assert proc.stdout.read(1)==b'\n';assert hashlib.sha256(data).hexdigest()==expected,rel
proc.stdin.close();proc.wait();assert proc.returncode==0
print('Verified exact SHA-256 of',len(checks),'recovered starting-state files in Git HEAD')
