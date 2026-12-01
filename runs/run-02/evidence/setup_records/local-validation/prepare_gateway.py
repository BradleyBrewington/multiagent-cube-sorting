import sys,json,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import gateway
test=base64.b64encode((ROOT/'pens/test_pens.py').read_bytes()).decode()
script='''import json,subprocess,shutil,base64,os
from pathlib import Path
root=Path('/opt/armfarm-server');backup=Path('/var/backups/armfarm-repeat-20261119');backup.mkdir(exist_ok=True)
check="import sys,json;from pathlib import Path;sys.path[:0]=['/opt/armfarm-server','/opt/armfarm-storage'];from pens.store import Pens;from server.store import Store;c=json.loads(Path('/etc/armfarm-server/config.json').read_text());assert not Pens(Store(c.get('dsn','dbname=armfarm'))).active_runs()"
subprocess.run(['sudo','-u','armfarm','/opt/armfarm-storage/venv/bin/python','-c',check],check=True,capture_output=True)
changes={}
for name in ('pens/model.py','pens/static/index.html'):
 p=root/name;s=p.read_text();b=backup/name;b.parent.mkdir(parents=True,exist_ok=True)
 assert not b.exists(),'Backup exists; inspect before retry'
 shutil.copy2(p,b)
 if name.endswith('model.py'):
  assert "c['duration_minutes'] <= 120" in s
  changed=s.replace("c['duration_minutes'] <= 120","c['duration_minutes'] <= 240").replace('1–120 minutes','1–240 minutes')
 else:
  assert 'max="120"' in s
  changed=s.replace('max="120"','max="240"').replace('Choose 1–120','Choose 1–240')
 changes[name]=changed
stage=Path('/var/tmp/armfarm-repeat-tests-20261119');stage.mkdir(exist_ok=True)
shutil.copytree(root/'pens',stage/'pens',dirs_exist_ok=True)
for name,s in changes.items():(stage/name).write_text(s)
(stage/'pens/test_pens.py').write_bytes(base64.b64decode(TEST))
test=subprocess.run(['/opt/armfarm-storage/venv/bin/python','-m','unittest','pens.test_pens.ModelTests','-q'],cwd=stage,env={**os.environ,'PYTHONPATH':str(stage)+':/opt/armfarm-server:/opt/armfarm-storage'},capture_output=True,text=True,timeout=30)
assert test.returncode==0,test.stderr
for name,s in changes.items():
 p=root/name;t=p.with_suffix(p.suffix+'.repeat-new');t.write_text(s);t.chmod(0o644);t.replace(p)
subprocess.run(['systemctl','restart','armfarm-pens','armfarm-pen-worker'],check=True,capture_output=True)
status=subprocess.run(['systemctl','is-active','armfarm-pens','armfarm-pen-worker'],check=True,capture_output=True,text=True)
print(json.dumps({'tests':test.stderr,'services':status.stdout,'backup':str(backup),'changed':list(changes)}))
'''.replace('TEST',repr(test))
data=gateway('exec('+ascii(script)+')',timeout=75);(OUT/'duration-deployment.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))
