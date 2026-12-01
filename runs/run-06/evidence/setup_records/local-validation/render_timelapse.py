import hashlib,importlib.util,json,socket,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
RID=json.loads((OUT/'run.json').read_text())['run_id']
DEST=Path('C:/Users/bmbre/Downloads/ArmFarm-repeat6-2026-11-20');DEST.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('soccer',ROOT/'validation/soccer-timelapse-20261119/remote.py');soccer=importlib.util.module_from_spec(spec);spec.loader.exec_module(soccer)
meta=soccer.remote("import json;from pathlib import Path;p=Path('/home/pi/arm-experiment-camera/recordings')/"+repr(RID)+";d=json.loads((p/'recording.json').read_text());assert d['state'] in ('encoding','completed'),d;print(json.dumps({'recording':d,'frame_manifest':(p/'frames.jsonl').read_text(),'errors':(p/'errors.jsonl').read_text()}))")
for name,data in [('recording.json',json.dumps(meta['recording'],indent=2)),('frames.jsonl',meta['frame_manifest']),('errors.jsonl',meta['errors'])]:(DEST/name).write_text(data,encoding='utf-8')
count=meta['recording']['frames'];print(json.dumps({'frames':count,'state':meta['recording']['state'],'destination':str(DEST)}),flush=True)
target=socket.gethostbyname('soccer-pi.local')
base=['ssh','-o','BatchMode=yes','-o','IPQoS=none','-o','StrictHostKeyChecking=yes','-o','HostKeyAlias=soccer-pi.local','-o','ConnectTimeout=20','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=3','-o','ProxyCommand=ssh -F '+(ROOT/'.armfarm/remote-inspect-ssh.conf').as_posix()+' -W '+target+':22 protopi4','pi@'+target,'sudo python3 -']
script=r"""import hashlib,json,sys
from pathlib import Path
p=Path('/home/pi/arm-experiment-camera/recordings')/RID
m=json.loads((p/'recording.json').read_text());assert m['state'] in ('encoding','completed')
rows=[json.loads(line) for line in (p/'frames.jsonl').read_text().splitlines()];assert len(rows)==COUNT
for i,row in enumerate(rows,1):
 assert row['index']==i
 path=(p/row['path']).resolve();assert path.is_relative_to((p/'frames').resolve())
 data=path.read_bytes();assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
 sys.stdout.buffer.write(data)
sys.stdout.buffer.flush()
print(json.dumps({'source_frames_hash_verified':len(rows),'bytes':sum(r['bytes'] for r in rows)}),file=sys.stderr)
""".replace('RID',repr(RID)).replace('COUNT',str(count))
video=DEST/'timelapse.mp4';partial=DEST/'timelapse.partial.mp4';assert not video.exists()
with (OUT/'timelapse-transfer.log').open('wb') as sshlog,(OUT/'timelapse-encoding.log').open('wb') as encodelog:
 remote=subprocess.Popen(base,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=sshlog)
 encode=subprocess.Popen(['ffmpeg','-nostdin','-y','-hide_banner','-loglevel','warning','-f','image2pipe','-framerate','30','-i','pipe:0','-an','-c:v','libx264','-threads','8','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','-progress',str(OUT/'timelapse-render-progress.txt'),str(partial)],stdin=remote.stdout,stdout=subprocess.DEVNULL,stderr=encodelog)
 remote.stdout.close();remote.stdin.write(script.encode());remote.stdin.close()
 start=time.monotonic()
 while encode.poll() is None:
  time.sleep(15)
  print(json.dumps({'encoding_seconds':round(time.monotonic()-start),'video_bytes':partial.stat().st_size if partial.exists() else 0}),flush=True)
 assert encode.returncode==0,(OUT/'timelapse-encoding.log').read_text(errors='replace')[-2000:]
 assert remote.wait(timeout=30)==0,(OUT/'timelapse-transfer.log').read_text(errors='replace')[-2000:]
probe=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration','-of','json',str(partial)],capture_output=True,text=True,check=True)
info=json.loads(probe.stdout);assert int(info['streams'][0]['nb_read_frames'])==count,info
check=subprocess.run(['ffmpeg','-v','error','-i',str(partial),'-f','null','-'],capture_output=True,text=True,check=True);assert not check.stderr.strip(),check.stderr
partial.replace(video)
with video.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
video.with_suffix('.mp4.sha256').write_text(sha+'  '+video.name+'\n')
report={'run_id':RID,'file':str(video),'sha256':sha,'bytes':video.stat().st_size,'source_frames_verified':count,'source_frame_hashes':(OUT/'timelapse-transfer.log').read_text().strip(),'ffprobe':info,'full_decode_verified':True,'encoding':{'encoder':'libx264','preset':'veryfast','crf':20,'fps':30,'threads':8,'location':'operator computer'}}
(DEST/'video-verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
