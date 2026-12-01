import base64,hashlib,json,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent;P=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw')
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import gateway
events=[json.loads(l) for l in (P/'records/events.jsonl').read_text(encoding='utf-8').splitlines()]
hashes=next(e['data']['code_sha256'] for e in events if e['type']=='run.started')
names=sorted(set(hashes)|{'codex_provider.py','group_chat.py','scene.py','shared_area.py','store.py','usage.py','provenance.py'})
script='''import base64,json,hashlib
from pathlib import Path
names=NAMES;items=[]
for name in names:
 backup=Path('/var/backups/armfarm-tool-contracts-20261119/pens')/name
 path=Path('/opt/armfarm-server/pens')/name
 if not path.exists():continue
 data=path.read_bytes();items.append({'name':name,'source_path':str(path),'sha256':hashlib.sha256(data).hexdigest(),'data':base64.b64encode(data).decode()})
print(json.dumps(items))
'''.replace('NAMES',repr(names))
rows=gateway(script);inventory=[]
for row in rows:
 data=base64.b64decode(row.pop('data'));name=row['name'];path=P/'runtime_source'/name;path.parent.mkdir(exist_ok=True);path.write_bytes(data)
 row.update(package_path=path.relative_to(P).as_posix(),run_start_sha256=hashes.get(name),matches_run_start=(row['sha256']==hashes[name]) if name in hashes else None)
 if name in hashes:assert row['matches_run_start'],row
 inventory.append(row)
(P/'records/runtime_source_inventory.json').write_text(json.dumps(inventory,indent=2))
for name in ('run.json','duration-deployment.json','final-check.json','starting-arrangement.json'):
 path=OUT/name
 if path.exists():
  dest=P/'setup_records'/name;dest.parent.mkdir(exist_ok=True);shutil.copy2(path,dest)
for path in OUT.glob('arm-*-fresh-workspace.json'):
 dest=P/'setup_records'/path.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(path,dest)
for path in OUT.glob('arm-*-*.jpg'):
 dest=P/'setup_records'/path.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(path,dest)
print(json.dumps({'runtime_sources':len(inventory),'run_start_hash_matches':sum(x['matches_run_start'] is True for x in inventory)}))
