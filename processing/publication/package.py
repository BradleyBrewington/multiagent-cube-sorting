from pathlib import Path
import hashlib,json,zipfile,sys,re,shutil
S=Path(__file__).parent;R=Path(r'C:\dev\multiagent-cube-sorting');D=Path(r'C:\Users\bmbre\Downloads');OUT=S/'releases';OUT.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
for n in map(int,sys.argv[1:]):
 root=S/'raw'/f'run-{n:02}';files=[p for p in sorted(root.rglob('*')) if p.is_file() and p.suffix not in ['.pyc','.lock']]
 rows=[{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
 save(R/'provenance'/f'run-{n:02}-release-files.json',rows)
 groups=[];cur=[];size=0
 for p in files:
  if size+p.stat().st_size>1_450_000_000 and cur:groups.append(cur);cur=[];size=0
  cur.append(p);size+=p.stat().st_size
 if cur:groups.append(cur)
 assets=[]
 for i,group in enumerate(groups,1):
  name=f'run-{n:02}-raw-part-{i:02}.zip';target=OUT/name
  with zipfile.ZipFile(target.with_suffix('.partial'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
   for p in group:z.write(p,f'run-{n:02}/'+p.relative_to(root).as_posix())
   z.write(R/'provenance'/f'run-{n:02}-release-files.json',f'run-{n:02}/PUBLIC_FILE_INVENTORY.json')
  target.with_suffix('.partial').replace(target)
  assert target.stat().st_size<2_000_000_000
  assets.append({'file':name,'bytes':target.stat().st_size,'sha256':sha(target),'files':len(group)})
  print('packaged',name,target.stat().st_size,flush=True)
 save(S/f'run-{n:02}-release-assets.json',assets)
