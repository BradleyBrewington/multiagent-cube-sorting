from pathlib import Path
import json,zipfile,hashlib,shutil,collections,re

D=Path(r'C:\Users\bmbre\Downloads'); W=Path(r'C:\dev\ArmFarm_init'); S=D/'ArmFarm-publication-staging'; R=Path(r'C:\dev\multiagent-cube-sorting')
ARMS=['arm-003','arm-004','arm-009','arm-008']
ARCHIVES={1:'ArmFarm-experiment-2026-11-18-raw.zip',2:'ArmFarm-experiment-2026-11-19-repeat2-raw.zip',3:'ArmFarm-experiment-2026-11-19-repeat3-raw.zip',5:'ArmFarm-experiment-2026-11-20-repeat5-raw.zip'}
SETUPS={1:'sorting-launch-20261118',2:'repeat-sorting-20261119',3:'repeat3-sorting-20261119',4:'repeat4-sorting-20261119',5:'repeat5-relaunch-20261120',6:'repeat6-sorting-20261120'}
def read(p):
 b=p.read_bytes();return json.loads(b.decode('utf-16') if b[:2]==b'\xff\xfe' else b.decode('utf-8-sig'))
def save(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def copy(a,b):
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
def jsonl(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()

inventory=[]
for i in range(1,7):
 out=S/'raw'/f'run-{i:02}';out.mkdir(parents=True,exist_ok=True)
 if i in ARCHIVES:
  with zipfile.ZipFile(D/ARCHIVES[i]) as z:
   for n in z.infolist():
    if n.is_dir():continue
    rel=Path(n.filename.split('/',1)[1]); target=out/rel
    assert target.resolve().is_relative_to(out.resolve())
    if not target.exists():
     target.parent.mkdir(parents=True,exist_ok=True)
     with z.open(n) as src,target.open('wb') as dst:shutil.copyfileobj(src,dst)
  inventory.append({'run':i,'source':ARCHIVES[i],'sha256':sha(D/ARCHIVES[i])})
 else:
  if i==4:
   source=D/'ArmFarm-repeat4-2026-11-19'; snap=read(source/'run-events.json')
   extra=D/'ArmFarm-topdown-composites/sources/run-04'
   for p in extra.rglob('*'):
    if p.is_file() and p.parts[-2]!='records':copy(p,out/p.relative_to(extra))
  else:source=D/'ArmFarm-repeat6-2026-11-20';snap=read(W/'validation'/SETUPS[i]/'sealed-live-snapshot.json')
  save(out/'records/run.json',snap['run']);jsonl(out/'records/events.jsonl',snap['events'])
  if 'messages' in snap:jsonl(out/'records/messages.jsonl',snap['messages'])
  for p in source.iterdir():
   if p.is_file() and p.name not in ['run-events.json','run-status.json']:copy(p,out/'soccer_camera'/p.name)
  if (source/'stills').exists():shutil.copytree(source/'stills',out/'soccer_camera/stills',dirs_exist_ok=True)
  inventory.append({'run':i,'source':str(source),'snapshot_source':str(W/'validation'/SETUPS[i])})
 # Launch evidence, cleanup records, operational fixes, observations (no credentials/config folders).
 setup=W/'validation'/SETUPS[i]
 for p in setup.rglob('*'):
  if p.is_file() and p.suffix.lower() in ['.json','.jsonl','.py','.txt','.md','.jpg','.png','.log'] and p.name not in ['live-verification.json','sealed-live-snapshot.json']:
   copy(p,out/'setup_records/local-validation'/p.relative_to(setup))
 chats=D/'ArmFarm-agent-chats-2026-11-18-to-20'
 for p in chats.glob(f'run-{i:02}-*'):
  if p.suffix in ['.txt','.jsonl']:copy(p,out/'chat'/('group-chat'+p.suffix))
 print('assembled',i,flush=True)
save(S/'source-inventory.json',inventory)

# Build exact content lookup before any public redactions; original bytes stay local.
hashes={}
for p in (S/'raw').rglob('*'):
 if p.is_file() and ('workspaces' in p.parts or 'runtime_source' in p.parts):hashes.setdefault(sha(p),p)
# Local current source is used only when it matches a recorded launch hash exactly.
for base in [W/'pens',W/'rental',W/'validation/sorting-launch-20261118',W/'validation/tool-contracts-20261119']:
 if base.exists():
  for p in base.rglob('*'):
   if p.is_file() and p.suffix in ['.py','.md','.json','.png','.npz']:hashes.setdefault(sha(p),p)

summary=[]
for i in range(1,7):
 raw=S/'raw'/f'run-{i:02}';out=R/'runs'/f'run-{i:02}';run=read(raw/'records/run.json')
 cfg=run.get('manifest',{}).get('config') or run.get('config');save(out/'configuration.json',cfg);save(out/'run.json',run)
 ev=[json.loads(l) for l in (raw/'records/events.jsonl').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
 for ext in ['txt','jsonl']:copy(raw/'chat'/('group-chat.'+ext),out/('groupchat.'+ext))
 counts={};reason_counts={};coverage={}
 for arm in ARMS:
  a=next(a for a in cfg['agents'] if arm in a.get('arms',[]));aid=a['id'];ad=out/'agents'/arm
  save(ad/'configuration.json',a)
  events=[e for e in ev if e.get('agent_id')==aid];jsonl(ad/'events.jsonl',events)
  provider=[e for e in events if e['type']=='provider.event'];jsonl(ad/'provider-events.jsonl',provider)
  reasons=[e for e in provider if e['data'].get('record',{}).get('item',{}).get('type')=='reasoning'];jsonl(ad/'reasoning.jsonl',reasons)
  lines=[]
  for e in reasons:
   item=e['data']['record']['item'];texts=item.get('summary',[])+item.get('content',[])
   lines.append('['+e['occurred_at']+']\n'+'\n'.join(t if isinstance(t,str) else json.dumps(t,ensure_ascii=False) for t in texts))
  (ad/'reasoning.txt').write_text('\n\n'.join(lines)+'\n',encoding='utf8')
  jsonl(ad/'tool-events.jsonl',[e for e in events if e['type'].startswith('tool.')])
  jsonl(ad/'starting-state/preflight.jsonl',[e for e in ev if e['type']=='arm.preflight' and e['data'].get('arm')==arm])
  fresh=W/'validation'/SETUPS[i]/(arm+'-fresh-workspace.json');matches=[];missing=[]
  if fresh.exists():
   f=read(fresh);save(ad/'starting-state/launch-file-manifest.json',f)
   for rel,meta in f['files'].items():
    h=meta['sha256'];p=hashes.get(h)
    if p:
     copy(p,ad/'starting-state/files'/rel);matches.append({'path':rel,'sha256':h,'source':str(p.relative_to(S)) if p.is_relative_to(S) else str(p)})
    else:missing.append({'path':rel,'sha256':h})
  else:
   # Run 1 has preflight input hashes, but no fresh-workspace inventory.
   pf=next(e['data'] for e in ev if e['type']=='arm.preflight' and e['data'].get('arm')==arm)
   for rel,h in pf.get('sorting_readiness',{}).get('input_hashes',{}).items():
    p=hashes.get(h)
    if p:
     name=rel.lstrip('/').replace(':','_');copy(p,ad/'starting-state/files'/name);matches.append({'path':name,'sha256':h})
    else:missing.append({'path':rel,'sha256':h})
  save(ad/'starting-state/recovery.json',{'method':'Exact SHA-256 matching against launch inventory or preflight input hashes. No unmatched file is asserted to be launch state.','recovered':matches,'unavailable':missing,'has_launch_inventory':fresh.exists()})
  coverage[arm]={'matched':len(matches),'missing':len(missing),'launch_inventory':fresh.exists()};counts[arm]=len(events);reason_counts[arm]=len(reasons)
  (ad/'starting-state/README.md').write_text('# Starting state\n\n`preflight.jsonl` records measured motor state, calibration, readiness and hashes. `configuration.json` in the parent folder records the agent settings. `files/` contains only bytes matched to a launch-time hash; `recovery.json` lists coverage and missing files. Public credential redaction can change a recovered file; original hashes remain in the manifest.\n\n'+('The launch filesystem inventory is preserved in `launch-file-manifest.json`.\n' if fresh.exists() else 'No complete launch filesystem inventory was found for run 1. Only preflight-hash-matched files are recovered here. The collected workspace in the release is a later snapshot, not a proven pristine start.\n'),encoding='utf8')
 # Copy text records and provenance; bulk media/workspaces remain in per-run release ZIP.
 for folder in ['records','setup_records','runtime_source','runtime_source_at_collection','indexes','agent_records','operational_change_records']:
  base=raw/folder
  if base.exists():
   for p in base.rglob('*'):
    if p.is_file() and p.suffix.lower() not in ['.jpg','.png','.npz','.mp4','.mjpg','.pyc'] and p.name!='events.jsonl' and p.stat().st_size<45_000_000:
     copy(p,out/'evidence'/folder/p.relative_to(base))
 posts=sum(1 for l in (out/'groupchat.jsonl').read_text(encoding='utf-8-sig').splitlines() if l.strip())
 summary.append({'run':i,'run_id':run.get('id',run.get('run_id')),'groupchat_messages':posts,'events':len(ev),'agent_event_counts':counts,'saved_reasoning_counts':reason_counts,'starting_state_recovery':coverage})
 print('indexed',i,summary[-1],flush=True)
save(R/'data/run-index.json',summary)
save(R/'provenance/source-inventory.json',inventory)
shutil.copytree(D/'ArmFarm-agent-chats-2026-11-18-to-20',R/'data/original-chat-exports',dirs_exist_ok=True)
# Preserve authored report and its figures, reference release-hosted video rather than putting huge MP4s into Git.
report=D/'ArmFarm-experiment-review';copy(report/'index.html',R/'report/index.html')
for p in (report/'assets').iterdir():
 if p.suffix.lower() in ['.jpg','.png','.svg']:copy(p,R/'report/assets'/p.name)
for name in ['build_page.py','joined.json']:
 copy(report/'review'/name,R/'analysis'/name)
for folder in ['topdown-composites-20261201','opening-discussions-20261201','experiment-review-20261201','run-review-20261201']:
 for p in (W/'validation'/folder).glob('*.py'):copy(p,R/'processing'/folder/p.name)
save(S/'assembly-complete.json',summary)
