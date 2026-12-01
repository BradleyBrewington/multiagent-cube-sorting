import concurrent.futures, hashlib, json, os, shutil, subprocess, tarfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOWNLOADS = Path('C:/Users/bmbre/Downloads')
OUT = DOWNLOADS / 'ArmFarm-topdown-composites'
OUT.mkdir(exist_ok=True)
ARCHIVES = {1:'ArmFarm-experiment-2026-11-18-raw',2:'ArmFarm-experiment-2026-11-19-repeat2-raw',3:'ArmFarm-experiment-2026-11-19-repeat3-raw',5:'ArmFarm-experiment-2026-11-20-repeat5-raw'}

def read_json(p):
    b=p.read_bytes()
    return json.loads(b.decode('utf-16') if b[:2]==b'\xff\xfe' else b.decode('utf-8-sig'))

def local(n, name):
    dest=OUT/'sources'/f'run-{n:02}'
    with zipfile.ZipFile(DOWNLOADS/(name+'.zip')) as z:
        for member in z.namelist():
            rel=Path(member).relative_to(name)
            if 'verification_attempt' in rel.parts: continue
            keep=(rel.parts[0]=='episodes' and rel.name in ('episode.json','frames.jsonl','top.mjpg')) or (rel.parts[0]=='records' and rel.name in ('run.json','events.jsonl')) or (rel.parts[0]=='gateway' and rel.suffix.lower() in ('.jpg','.jpeg','.png'))
            if not keep: continue
            target=dest/rel
            if target.exists() and target.stat().st_size==z.getinfo(member).file_size:continue
            target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(member) as src,target.open('wb') as dst:shutil.copyfileobj(src,dst)
    print('EXTRACTED',n,flush=True)

def extract_tar(tarpath,dest):
    with tarfile.open(tarpath) as tar:
        for m in tar:
            target=(dest/m.name).resolve()
            assert target.is_relative_to(dest.resolve()) and m.isfile(),m.name
            target.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(m) as src,target.open('wb') as dst:shutil.copyfileobj(src,dst)

def remote(arm):
    dest=OUT/'sources'/'run-04'
    cache=OUT/'transfers';cache.mkdir(exist_ok=True)
    tarpath=cache/(arm+'.tar.gz')
    if not tarpath.exists():
        if arm=='gateway':
            rid='e03e6aec-4e4a-4931-9152-f6f1bd10c730'
            code=f"""import tarfile,sys
from pathlib import Path
root=Path('/var/lib/armfarm-server/pens/{rid}')
t=tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz',compresslevel=1)
for p in root.rglob('*'):
 if p.is_file() and p.suffix.lower() in ('.jpg','.jpeg','.png'):
  t.add(p,arcname='gateway/'+str(p.relative_to(root)),recursive=False)
t.close()
"""
            command=['ssh','-F',str(ROOT/'.armfarm/remote-inspect-ssh.conf'),'-o','BatchMode=yes','protopi4','sudo python3 -']
        else:
            items=read_json(OUT/(arm+'-run4-inventory.json'))
            files=[(x['path']+'/'+name,'episodes/'+arm+'/'+x['id']+'/'+name) for x in items for name in ('episode.json','frames.jsonl','top.mjpg') if name in x['files']]
            code="import tarfile,sys\nt=tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz',compresslevel=1)\nfor p,n in "+repr(files)+":t.add(p,arcname=n,recursive=False)\nt.close()\n"
            command=['ssh','-F','none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=10','-o','IdentitiesOnly=yes','-o','HostKeyAlias='+arm+'.local','-o','UserKnownHostsFile='+str(ROOT/'.armfarm/rental-guest-known_hosts'),'-o','ProxyCommand=ssh -F "'+(ROOT/'.armfarm/remote-inspect-ssh.conf').as_posix()+'" -W 127.0.0.1:220'+arm[-2:]+' protopi4','-i',str(Path.home()/('.ssh/armfarm_'+arm+'_ed25519')),'-p','220'+arm[-2:],'armfarm@127.0.0.1','sudo python3 -']
        partial=tarpath.with_suffix('.partial')
        with partial.open('wb') as stream:
            r=subprocess.run(command,input=code.encode(),stdout=stream,stderr=subprocess.PIPE,timeout=900)
        if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace'))
        partial.replace(tarpath)
    extract_tar(tarpath,dest)
    print('RETRIEVED',arm,tarpath.stat().st_size,flush=True)

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        jobs=[ex.submit(local,n,name) for n,name in ARCHIVES.items()]+[ex.submit(remote,a) for a in ('arm-008','arm-009','arm-004','arm-003','gateway')]
        for j in concurrent.futures.as_completed(jobs):j.result()
    d=read_json(DOWNLOADS/'ArmFarm-repeat4-2026-11-19/run-events.json')
    dest=OUT/'sources/run-04/records';dest.mkdir(parents=True,exist_ok=True)
    (dest/'run.json').write_text(json.dumps(d['run']),encoding='utf-8')
    (dest/'events.jsonl').write_text('\n'.join(json.dumps(e) for e in d['events']),encoding='utf-8')
    print('ALL SOURCES READY',flush=True)
