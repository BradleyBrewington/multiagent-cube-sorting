import argparse,hashlib,json,subprocess
from pathlib import Path
import cv2,numpy as np
from reorder_videos import OUT,ORDER

def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,width,height,r_frame_rate,avg_frame_rate:format=duration','-of','json',str(p)]))
def verify(n):
 root=OUT/f'run-{n:02}';m=json.loads((root/'manifest.json').read_text(encoding='utf-8'));src=Path(m['source_video']);target=Path(m['video'])
 before=probe(src);after=probe(target);assert before==after,(before,after)
 packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,duration,flags','-of','json',str(target)]))['packets']
 assert all(p['pts']==i*1000 and p['duration']==1000 for i,p in enumerate(packets))
 keys=[i for i,p in enumerate(packets) if 'K' in p['flags']];assert max(b-a for a,b in zip(keys,keys[1:]))<=30
 # Check every message at its midpoint, plus frame endpoints and the survey motions.
 targets=[0,len(packets)-1]
 targets.extend(msg['output_start_tick']+msg['reading_ticks']//2 for msg in m['messages'])
 targets.extend(np.linspace(0,len(packets)-1,17,dtype=int).tolist());targets=sorted(set(targets))
 targets=targets[::2]+list(reversed(targets[1::2]))
 cap0=cv2.VideoCapture(str(src));cap1=cv2.VideoCapture(str(target));maximum=0;header_error=0
 for tick in targets:
  cap0.set(cv2.CAP_PROP_POS_FRAMES,tick);ok0,a=cap0.read();cap1.set(cv2.CAP_PROP_POS_FRAMES,tick);ok1,b=cap1.read();assert ok0 and ok1,tick
  expected=a.copy()
  for j in range(4):expected[42:,j*640:(j+1)*640]=a[42:,(3-j)*640:(4-j)*640]
  error=float(np.abs(expected.astype(np.float32)-b.astype(np.float32)).mean());assert error<5,(n,tick,error)
  he=float(np.abs(a[:42].astype(np.float32)-b[:42].astype(np.float32)).mean());assert he<5
  maximum=max(maximum,error);header_error=max(header_error,he)
  if tick==targets[len(targets)//2]:cv2.imwrite(str(root/'decoded-preview.jpg'),b)
 cap0.release();cap1.release()
 assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()==m['source_sha256']
 result=dict(run=n,order=ORDER,source_preserved=True,duration=float(after['format']['duration']),frames=len(packets),constant_fps=30,all_timestamps_preserved=True,all_message_midpoints_checked=True,seek_checks=len(targets),max_reordering_error=maximum,max_header_error=header_error,sha256=hashlib.file_digest(target.open('rb'),'sha256').hexdigest())
 (root/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('runs',nargs='+',type=int);args=ap.parse_args()
 for n in args.runs:verify(n)
