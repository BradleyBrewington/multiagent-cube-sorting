from pathlib import Path
import tarfile,shutil,concurrent.futures
S=Path(__file__).parent
arms=[]
for partial in (S/'remote').glob('*.tar.partial'):
 arm=partial.name.split('.')[0];arms.append(arm);count=0
 try:
  with tarfile.open(partial,'r|gz') as t:
   for m in t:
    target=(S/'remote-extracted'/m.name).resolve();assert target.is_relative_to((S/'remote-extracted').resolve()) and m.isfile()
    target.parent.mkdir(parents=True,exist_ok=True);tmp=target.with_name(target.name+'.extracting')
    with t.extractfile(m) as a,tmp.open('wb') as b:shutil.copyfileobj(a,b)
    assert tmp.stat().st_size==m.size;tmp.replace(target);count+=1
 except (EOFError,tarfile.ReadError,OSError) as e:print('Recovered',arm,count,'complete files from interrupted transfer',flush=True)
 # Keep original partial stream for local provenance; never publish it as a complete archive.
 partial.rename(partial.with_name(partial.name+'.interrupted'))
known={p.relative_to(S/'remote-extracted').as_posix():p.stat().st_size for p in (S/'remote-extracted').rglob('*') if p.is_file() and not p.name.endswith('.extracting')}
source=(S/'collect_remote.py').read_text();source=source[:source.index('with concurrent.futures.ThreadPoolExecutor(max_workers=5)')]
source=source.replace('timeout=900','timeout=3600')
source=source.replace("t.add(p,arcname=prefix+'/'+str(p.relative_to(root)),recursive=False)","name=prefix+'/'+str(p.relative_to(root))\n  if KNOWN.get(name)==p.stat().st_size:continue\n  t.add(p,arcname=name,recursive=False)")
source=source.replace("RUNS=REPLACE_RUNS","RUNS=REPLACE_RUNS\nKNOWN="+repr(known))
scope={'__file__':str(S/'collect_remote.py')};exec(compile(source,str(S/'collect_remote.py'),'exec'),scope)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 for f in concurrent.futures.as_completed([ex.submit(scope['work'],arm) for arm in arms]):f.result()
