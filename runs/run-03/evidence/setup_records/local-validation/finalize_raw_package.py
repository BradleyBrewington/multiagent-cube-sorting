import hashlib,json,zipfile,sys
from pathlib import Path
from datetime import datetime,timezone
P=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-19-repeat3-raw')
RID='0eb4265e-e3c7-4975-988a-55c9e924c731'
def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
verified=0
for manifest in (P/'records').glob('*source_files.json'):
 for row in json.loads(manifest.read_text(encoding='utf-8')):
  p=P/row['package_path'];assert p.is_file() and p.stat().st_size==row['bytes'],row['package_path']
  assert digest(p)==row['sha256'],row['package_path'];verified+=1
print(json.dumps({'source_files_hash_verified':verified}),flush=True)
links=json.loads((P/'records/episode_links.json').read_text(encoding='utf-8'))
expected={(e['arm'],e['episode_id']) for e in links};actual=set();eps=[];frames=0
for path in sorted(P.glob('episodes/*/*/episode.json')):
 arm=path.parent.parent.name;eid=path.parent.name;d=json.loads(path.read_text(encoding='utf-8'))
 assert d['pen_run_id']==RID,(arm,eid)
 assert d['id']==eid,(arm,eid)
 actual.add((arm,eid))
 with (path.parent/'frames.jsonl').open(encoding='utf-8') as f:n=sum(1 for l in f if l.strip())
 frames+=n
 eps.append({'arm':arm,'episode_id':eid,'operation_id':d.get('operation_id'),'started':d.get('started'),'finished':d.get('finished'),'episode_purpose':d.get('episode_purpose'),'success':d.get('success'),'quality_flags':d.get('quality_flags'),'recorded_frames':d.get('frames'),'frame_rows':n,'path':path.parent.relative_to(P).as_posix(),'metadata_path':path.relative_to(P).as_posix()})
assert expected==actual,{'missing':list(expected-actual),'extra':list(actual-expected)}
(P/'indexes/episodes.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in eps),encoding='utf-8')
events=[json.loads(l) for l in (P/'records/events.jsonl').read_text(encoding='utf-8').splitlines()]
assert len(events)==len({e['id'] for e in events})
photos=[json.loads(l) for l in (P/'indexes/photos.jsonl').read_text(encoding='utf-8').splitlines()]
keys=[json.loads(l) for l in (P/'indexes/key_photos.jsonl').read_text(encoding='utf-8').splitlines()]
assert len(photos)>0 and len([e for e in events if e['type']=='board.posted'])>0
counts={'run_id':RID,'exported_at_utc':datetime.now(timezone.utc).isoformat(),'events':len(events),'group_chat_posts':len([e for e in events if e['type']=='board.posted']),'episodes':len(eps),'recorded_frame_rows':frames,'observation_stills':len(photos),'key_photo_copies':len(keys),'arm008_survey_photo_copies':sum(x['group']=='arm-008_survey' for x in keys),'source_files_hash_verified':verified,'missing_episodes':[],'source_hash_mismatches':[],'excluded_files_manifest':'records/excluded_files.json'}
(P/'package_manifest.json').write_text(json.dumps(counts,indent=2),encoding='utf-8')
run=json.loads((P/'records/run.json').read_text(encoding='utf-8'))
counts.update(run_state_at_export=run['state'],lifecycle_closed=run['state'] in ('completed','stopped','failed'))
(P/'package_manifest.json').write_text(json.dumps(counts,indent=2),encoding='utf-8')
files=sorted(p for p in P.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt')
(P/'SHA256SUMS.txt').write_text(''.join(digest(p)+'  '+p.relative_to(P).as_posix()+'\n' for p in files),encoding='utf-8')
if '--verify-only' in sys.argv:
 print(json.dumps({'verified_directory':str(P),'counts':counts}),flush=True);sys.exit()
dest=P.with_suffix('.zip');assert not dest.exists(),str(dest)
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as archive:
 for f in sorted(P.rglob('*')):
  if f.is_file():archive.write(f,arcname=P.name+'/'+f.relative_to(P).as_posix())
print(json.dumps({'zip_written':str(dest),'bytes':dest.stat().st_size}),flush=True)
with zipfile.ZipFile(dest) as archive:assert archive.testzip() is None
sha=digest(dest);dest.with_suffix('.zip.sha256').write_text(sha+'  '+dest.name+'\n',encoding='ascii')
print(json.dumps({'verified_zip':str(dest),'sha256':sha,'counts':counts}),flush=True)
