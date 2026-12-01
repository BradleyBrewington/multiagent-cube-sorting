import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/availability-20261105'))
from ops import gateway
names=['shared_area.py','test_shared_area.py','scene.py','test_scene.py','model.py','runtime.py','mcp.py','station.py','test_station.py','test_freshness.py','test_ownership.py']
payload={n:(ROOT/'pens'/n).read_text(encoding='utf-8') for n in names if (ROOT/'pens'/n).exists()}
extra={'recording/__init__.py':'','recording/access.py':(ROOT/'recording/access.py').read_text(encoding='utf-8')}
extra.update({'runner/__init__.py':"__path__.append('/opt/armfarm-server/runner')\n",'runner/database_mcp.py':(ROOT/'runner/database_mcp.py').read_text(encoding='utf-8')})
code='''import json,subprocess,shutil,os
from pathlib import Path
payload=PAYLOAD
extra=EXTRA
root=Path('/var/tmp/armfarm-sorting-tests-20261118');root.mkdir(exist_ok=True)
(root/'pens').mkdir(exist_ok=True)
# The provider binary is hundreds of MB and not used by these unit tests.
# Copy only Python modules to avoid unnecessary writes on the gateway SD card.
for source in Path('/opt/armfarm-server/pens').glob('*.py'):
 shutil.copy2(source,root/'pens'/source.name)
for name,source in payload.items():(root/'pens'/name).write_text(source)
for name,source in extra.items():
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
env=dict(os.environ,PYTHONPATH=str(root)+':/opt/armfarm-server:/opt/armfarm-storage',PYTHONDONTWRITEBYTECODE='1')
r=subprocess.run(['/opt/armfarm-storage/venv/bin/python','-m','unittest','pens.test_shared_area','pens.test_scene','pens.test_station','pens.test_freshness','-v'],cwd=root,env=env,capture_output=True,text=True,timeout=80)
print(json.dumps({'exit':r.returncode,'output':r.stdout+r.stderr,'test_root':str(root)}))
'''.replace('PAYLOAD',ascii(payload)).replace('EXTRA',ascii(extra))
r=gateway(code,timeout=100);(OUT/'software-tests.json').write_text(json.dumps(r,indent=2));print(r['output']);sys.exit(r['exit'])
