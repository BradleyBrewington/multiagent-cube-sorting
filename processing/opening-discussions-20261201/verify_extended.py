import bisect,hashlib,json,subprocess,argparse
from pathlib import Path
import cv2,numpy as np

OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-extended')
def verify(n):
 root=OUT/f'run-{n:02}';m=json.loads((root/'manifest.json').read_text(encoding='utf-8'));rows=json.loads((root/'timeline.json').read_text());video=Path(m['video'])
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,avg_frame_rate,nb_frames,width,height:format=duration','-of','json',str(video)]))
 stream=probe['streams'][0]
 assert stream['r_frame_rate']==stream['avg_frame_rate']=='30/1'
 assert int(stream['nb_frames'])==m['output_ticks']
 assert abs(float(probe['format']['duration'])-m['duration'])<.001
 packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,duration,flags','-of','json',str(video)]))['packets']
 assert all(p['pts']==i*1000 and p['duration']==1000 for i,p in enumerate(packets))
 keys=[i for i,p in enumerate(packets) if 'K' in p['flags']];assert max(b-a for a,b in zip(keys,keys[1:]))<=30
 readings=[r for r in rows if r['kind']=='reading'];messages={m['id']:m for m in m['messages']}
 assert len(readings)==m['message_count']
 targets=[]
 for r in readings:
  assert r['ticks']==messages[r['message_id']]['word_count']*9
  targets.extend([r['output_start_tick'],r['output_start_tick']+r['ticks']//2,r['output_start_tick']+r['ticks']-1])
 advances=[r for r in rows if r['kind']=='advance_with_message']
 targets.extend(r['output_start_tick'] for r in advances[::max(1,len(advances)//40)])
 targets=sorted(set(targets));targets=targets[::2]+list(reversed(targets[1::2]))
 starts=[r['output_start_tick'] for r in rows];cap=cv2.VideoCapture(str(video));maximum=0;cache={}
 for tick in targets:
  cap.set(cv2.CAP_PROP_POS_FRAMES,tick);ok,im=cap.read();assert ok
  r=rows[bisect.bisect_right(starts,tick)-1];msg=messages[r['message_id']];j=m['order'].index(msg['arm'])
  if r['image'] not in cache:
   if len(cache)>8:cache.clear()
   cache[r['image']]=cv2.imread(r['image'])
  expected=cache[r['image']];crop=(slice(495,1090),slice(j*640+20,(j+1)*640-20))
  error=float(np.abs(im[crop].astype(np.float32)-expected[crop].astype(np.float32)).mean());assert error<5,(n,tick,error)
  assert im[crop].std()>8
  maximum=max(maximum,error)
 cap.release()
 assert all(rows[i]['experiment_time']<=rows[i+1]['experiment_time'] for i in range(len(rows)-1))
 assert abs(rows[-1]['elapsed']-m['cutoff_elapsed'])<.001
 result=dict(run=n,duration=m['duration'],cutoff_elapsed=m['cutoff_elapsed'],message_count=m['message_count'],constant_fps=30,regular_timestamps=True,reading_duration_exact=True,random_seek_checks=len(targets),maximum_image_error=maximum,sha256=hashlib.file_digest(video.open('rb'),'sha256').hexdigest())
 (root/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('runs',nargs='+',type=int);args=ap.parse_args()
 for n in args.runs:verify(n)
