"""Extend runs 1/2 through neighbor surveys and peer responses; retain prior exports."""
import importlib.util,json,subprocess,argparse
from pathlib import Path
from PIL import Image,ImageDraw

spec=importlib.util.spec_from_file_location('opening',Path(__file__).with_name('build.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-extended')
b.CUTOFFS.update({1:1110,2:4140})

class Extended(b.Builder):
 def __init__(self,n):
  super().__init__(n)
  self.video=b.OUT/f'run-{n:02}-workspace-exploration-extended.mp4'
  assert not self.video.exists(),self.video
  self.active=None
 def canvas(self,t,paused=False):
  im,ids=super().canvas(t,paused)
  dr=ImageDraw.Draw(im);dr.rectangle((0,0,1300,42),fill=b.BG)
  dr.text((18,12),f'RUN {self.n:02}  /  WORKSPACE EXPLORATION',font=b.font(25,True),fill=(237,241,245))
  return im,ids
 def travel(self,lo,hi):
  import math
  if hi<=lo:return
  count=max(1,math.ceil((hi-lo)/b.SPEED*b.FPS-1e-7))
  for k in range(count):
   t=lo+(hi-lo)*k/count;im,ids=self.canvas(t)
   if self.active:
    m,layer=self.active
    im=Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB')
    self.emit(im,t,1,'advance_with_message',ids,m,1)
   else:self.emit(im,t,1,'advance',ids)
 def fade(self,t):
  if not self.active:return
  m,layer=self.active;base,ids=self.canvas(t,True)
  for k in range(9):
   opacity=(8-k)/9;fade=layer.copy();fade.putalpha(layer.getchannel('A').point(lambda a:round(a*opacity)))
   im=Image.alpha_composite(base.convert('RGBA'),fade).convert('RGB')
   self.emit(im,t,1,'fade',ids,m,opacity)
  m['output_end_tick']=self.tick
 def prepare(self):
  last=self.start
  for m in self.messages:
   self.travel(last,m['time']);self.fade(m['time'])
   base,ids=self.canvas(m['time'],True);layer=self.bubble(m)
   im=Image.alpha_composite(base.convert('RGBA'),layer).convert('RGB')
   m['output_start_tick']=self.tick
   self.emit(im,m['time'],m['reading_ticks'],'reading',ids,m,1)
   im.save(self.root/f'message-{m["sequence"]:03}-preview.jpg',quality=92)
   self.active=(m,layer);last=m['time']
  self.travel(last,self.end);self.fade(self.end)
  im,ids=self.canvas(self.end);self.emit(im,self.end,1,'cutoff',ids)
  self.concat.close()
  manifest=dict(run=self.n,run_id=self.idx['run_id'],video=str(self.video),resolution=[b.W,b.H],fps_timebase=30,variable_frame_rate=False,frame_rate=30,base_speed=60,words_per_minute=200,seconds_per_word=.3,fade_seconds=.3,order=b.ORDER,cutoff_elapsed=b.CUTOFFS[self.n],cutoff_basis='Extended through physical neighbor surveys and subsequent peer responses and revised planning.',start=self.start,cutoff=self.end,message_count=len(self.messages),word_count=sum(m['word_count'] for m in self.messages),output_ticks=self.tick,duration=self.tick/30,encoded_images=self.serial,messages=self.messages,existing_videos_modified=False,keyframe_interval_frames=30,transition_behavior='Current message persists while cameras advance; fade immediately before the next message.')
  for name,data in [('manifest.json',manifest),('timeline.json',self.timeline),('layout.json',self.layout)]:
   (self.root/name).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
  print('PREPARED',self.n,'messages',len(self.messages),'duration',self.tick/30,flush=True)
 def encode(self):
  with (self.root/'encode.log').open('w') as log:
   cmd=['ffmpeg','-n','-hide_banner','-loglevel','warning','-safe','0','-f','concat','-i',str(self.root/'frames.ffconcat'),'-vf','fps=30:round=near','-frames:v',str(self.tick),'-an','-c:v','h264_amf','-usage','transcoding','-quality','quality','-rc','cqp','-qp_i','18','-qp_p','20','-bf','0','-g','30','-profile:v','high','-pix_fmt','yuv420p','-r','30','-fps_mode','cfr','-video_track_timescale','30000','-movflags','+faststart',str(self.video)]
   subprocess.run(cmd,stdout=log,stderr=log,check=True)
  print('ENCODED',self.n,str(self.video),flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('runs',nargs='+',type=int);args=ap.parse_args()
 b.OUT.mkdir(exist_ok=True)
 for n in args.runs:
  obj=Extended(n);obj.prepare();obj.encode()
