from pathlib import Path
import shutil,json,collections
S=Path(__file__).parent;R=Path(r'C:\dev\multiagent-cube-sorting')
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
def cp(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
assert all((S/'remote-extracted/collection'/(arm+'.json')).exists() for arm in ['gateway','arm-003','arm-004','arm-009','arm-008'])
for n in [4,6]:
 src=S/'remote-extracted'/f'run-{n:02}';dst=S/'raw'/f'run-{n:02}'
 for p in src.rglob('*'):
  if p.is_file() and not p.name.endswith('.extracting'):cp(p,dst/p.relative_to(src))
 for p in (S/'remote-extracted/collection').glob('*.json'):cp(p,dst/'records/publication-collection'/p.name)
 ev=[json.loads(l) for l in (dst/'records/events.jsonl').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
 expected={(e['data']['designation'],e['data']['id']) for e in ev if e['type']=='episode.started'}
 actual={(p.parent.parent.name,p.parent.name) for p in (dst/'episodes').glob('*/*/episode.json')}
 missing=sorted(expected-actual)
 coverage={'expected_episodes':len(expected),'collected_episodes':len(actual),'missing':missing,'cameras':dict(collections.Counter(p.name for p in (dst/'episodes').glob('*/*/*.mjpg'))),'source':'read-only station retrieval and original saved run events'}
 save(R/'runs'/f'run-{n:02}'/'recording-coverage.json',coverage);save(dst/'records/publication-recording-coverage.json',coverage)
 assert not missing,coverage
 print('recordings verified',n,coverage,flush=True)
for n in range(1,7):
 raw=S/'raw'/f'run-{n:02}';root=R/'runs'/f'run-{n:02}'
 for arm in ['arm-003','arm-004','arm-009','arm-008']:
  src=raw/'workspaces'/arm
  if not src.exists():continue
  for p in src.rglob('*'):
   if p.is_file() and p.suffix.lower() in ['.py','.json','.jsonl','.md','.txt','.log','.stderr'] and p.stat().st_size<45_000_000:
    cp(p,root/'agents'/arm/'collected-workspace'/p.relative_to(src))
  dest=root/'agents'/arm/'collected-workspace/README-publication.md'
  dest.write_text('# Collected workspace snapshots\n\nThese files were collected after launch and may include changes made by the agent. They are not asserted to be pristine starting files. Original snapshot subdirectories are preserved. Images, calibration binaries, and recordings are in the per-run release archives. See `../starting-state/` for hash-verified launch files and `../../../MEDIA.md` at the repository root for download links.\n',encoding='utf8')
for p in (S/'remote-extracted/collection').glob('*.json'):cp(p,R/'provenance/remote-collection'/p.name)
# Carry preservation utilities and exclude local transfer caches/auth tools from the repository.
for name in ['assemble.py','finish.py','package.py','collect_remote.py','resume_remote.py','merge_remote.py','verify_git.py']:
 cp(S/name,R/'processing/publication'/name)
for p in [R/'README.md',R/'PROVENANCE.md']:
 t=p.read_text(encoding='utf8').replace('Incomplete; stopped','Incomplete').replace('Run 2 was stopped incomplete.','Run 2 ended incomplete.');p.write_text(t,encoding='utf8')
print('Merged full remote recordings and indexed collected workspaces',flush=True)
