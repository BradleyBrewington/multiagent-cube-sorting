"""Separate opening-discussion edits. Original MP4s are never modified."""
import argparse,bisect,datetime as dt,hashlib,json,math,re,subprocess,time
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont

BASE=Path('C:/Users/bmbre/Downloads/ArmFarm-topdown-composites')
CHAT=Path('C:/Users/bmbre/Downloads/ArmFarm-agent-chats-2026-11-18-to-20')
OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-opening-discussions')
ORDER=['arm-008','arm-009','arm-004','arm-003']
COLORS=[(114,215,185),(244,195,115),(191,177,225),(119,201,231)]
W,H,FPS,SPEED=2560,1120,30,60
BG=(16,22,29)
CUTOFFS={1:496.8,2:340.8,3:311.8,4:302.9,5:219.3}
CUTOFF_ARMS={1:'arm-004',2:'arm-003',3:'arm-003',4:'arm-004',5:'arm-009'}

def font(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if bold else '')+'.ttf',size)
def stamp(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def clock(s):
    s=max(0,int(s));return f'{s//3600:02}:{s//60%60:02}:{s%60:02}'

def wrap(text,f,width):
    lines=[]
    for para in text.split('\n'):
        line=''
        for word in para.split():
            candidate=(line+' '+word).strip()
            if f.getlength(candidate)<=width:line=candidate;continue
            if line:lines.append(line);line=''
            while f.getlength(word)>width:
                k=1
                while k<len(word) and f.getlength(word[:k+1])<=width:k+=1
                lines.append(word[:k]);word=word[k:]
            line=word
        lines.append(line)
    return lines

class Builder:
    def __init__(self,n):
        self.n=n;self.idx=json.loads((BASE/f'run-{n:02}-source-index.json').read_text());self.start=self.idx['start'];self.end=self.start+CUTOFFS[n]
        self.root=OUT/f'run-{n:02}';self.root.mkdir(parents=True,exist_ok=True);self.images=self.root/'render-frames';self.images.mkdir(exist_ok=True)
        self.video=OUT/f'run-{n:02}-opening-discussion.mp4'
        if self.video.exists():raise FileExistsError('Refusing to overwrite '+str(self.video))
        run=json.loads((BASE/f'sources/run-{n:02}/records/run.json').read_text());self.agent_arm={a['id']:a['arms'][0] for a in run['manifest']['config']['agents']}
        rows=[json.loads(l) for l in next(CHAT.glob(f'run-{n:02}-*.jsonl')).read_text(encoding='utf-8-sig').splitlines()]
        rows=sorted(rows,key=lambda e:stamp(e['occurred_at']))
        self.messages=[]
        for seq,e in enumerate(rows,1):
            t=stamp(e['occurred_at'])
            if not self.start<=t<self.end:continue
            text=e['data']['text'];words=len(re.findall(r'\S+',text))
            self.messages.append(dict(sequence=seq,id=e['data']['id'],arm=self.agent_arm[e['agent_id']],time=t,elapsed=t-self.start,text=text,word_count=words,reading_seconds=words*.3,reading_ticks=words*9))
        self.times={a:[f['t'] for f in self.idx['frames'][a]] for a in ORDER};self.cache={};self.timeline=[];self.tick=0;self.serial=0;self.layout=[]
        self.concat=(self.root/'frames.ffconcat').open('w',encoding='utf-8');self.concat.write('ffconcat version 1.0\n')

    def camera(self,f):
        key=(f['path'],f['offset'],f['length'])
        if key not in self.cache:
            with open(f['path'],'rb') as s:s.seek(f['offset']);b=s.read(f['length'])
            assert hashlib.sha256(b).hexdigest()==f['sha256']
            im=Image.open(__import__('io').BytesIO(b)).convert('RGB').resize((640,360),Image.Resampling.LANCZOS)
            if len(self.cache)>20:self.cache.clear()
            self.cache[key]=im
        return self.cache[key]

    def canvas(self,t,paused=False):
        im=Image.new('RGB',(W,H),BG);dr=ImageDraw.Draw(im)
        dr.text((18,12),f'RUN {self.n:02}  /  INITIAL DISCUSSION',font=font(25,True),fill=(237,241,245))
        wall=dt.datetime.fromtimestamp(t,dt.timezone(dt.timedelta(hours=-6))).strftime('%H:%M:%S CST')
        status='PAUSED FOR READING' if paused else '60x'
        dr.text((1620,12),f'{wall}    |    ELAPSED {clock(t-self.start)}    |    {status}',font=font(23),fill=(201,210,222))
        ids=[]
        for j,a in enumerate(ORDER):
            k=max(0,bisect.bisect_right(self.times[a],t)-1);ids.append(k);f=self.idx['frames'][a][k];x=j*640
            im.paste(self.camera(f),(x,76))
            dr.text((x+18,46),a.upper()+'  /  TOP',font=font(24,True),fill=COLORS[j])
            age=t-f['t']
            label='FIRST AVAILABLE IMAGE' if age<0 else ('HELD FRAME' if age>.3 else ('OBSERVATION PHOTO' if f['kind']=='photo' else 'RECORDED VIDEO'))
            dr.text((x+16,447),label+f'  ·  capture +{clock(f["t"]-self.start)}',font=font(19),fill=(160,172,189))
            if j:dr.line([(x,42),(x,H-30)],fill=(40,49,61),width=2)
        return im,ids

    def bubble(self,m):
        j=ORDER.index(m['arm']);x=j*640+20;y=502;width=600
        size=30
        while size>=24:
            f=font(size);lines=wrap(m['text'],f,width-48);step=size+9;height=84+len(lines)*step+26
            if y+height<=H-30:break
            size-=1
        assert y+height<=H-30,(m['id'],height,len(lines))
        layer=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(layer)
        dr.polygon([(j*640+306,y),(j*640+320,y-17),(j*640+334,y)],fill=(*COLORS[j],255))
        dr.rounded_rectangle((x,y,x+width,y+height),radius=16,fill=(30,42,55,255),outline=(*COLORS[j],255),width=3)
        dr.text((x+24,y+20),m['arm'].upper(),font=font(25,True),fill=(*COLORS[j],255))
        dr.text((x+248,y+23),f'GROUPCHAT #{m["sequence"]}  ·  +{clock(m["elapsed"])}',font=font(19),fill=(187,199,214,255))
        for k,line in enumerate(lines):dr.text((x+24,y+75+k*step),line,font=f,fill=(243,246,249,255))
        self.layout.append(dict(message_id=m['id'],arm=m['arm'],font_size=size,lines=lines,bounds=[x,y,x+width,y+height],text_max_width=max(f.getlength(s) for s in lines)))
        return layer

    def emit(self,im,t,ticks,kind,ids,message=None,alpha=None):
        assert ticks>=1
        path=self.images/f'{self.serial:06}.png';im.save(path,compress_level=1)
        # concat durations and all holds are quantized to the common 30 Hz timebase.
        self.concat.write(f"file '{path.as_posix()}'\noption framerate 30\nduration {ticks/FPS:.9f}\n")
        self.timeline.append(dict(image=str(path),output_start_tick=self.tick,ticks=ticks,experiment_time=t,elapsed=t-self.start,kind=kind,source_indices=ids,message_id=None if message is None else message['id'],alpha=alpha))
        self.tick+=ticks;self.serial+=1

    def travel(self,lo,hi):
        if hi<=lo:return
        count=max(1,math.ceil((hi-lo)/SPEED*FPS-1e-7))
        for k in range(count):
            # Every inter-message segment reaches the next exact message timestamp.
            t=lo+(hi-lo)*k/count;im,ids=self.canvas(t)
            self.emit(im,t,1,'advance',ids)

    def prepare(self):
        last=self.start
        for m in self.messages:
            self.travel(last,m['time']);base,ids=self.canvas(m['time'],True);layer=self.bubble(m)
            image=Image.alpha_composite(base.convert('RGBA'),layer).convert('RGB');m['output_start_tick']=self.tick
            self.emit(image,m['time'],m['reading_ticks'],'reading',ids,m,1)
            image.save(self.root/f'message-{m["sequence"]:03}-preview.jpg',quality=90)
            for k in range(9):
                opacity=(8-k)/9;fade=layer.copy();fade.putalpha(layer.getchannel('A').point(lambda a:round(a*opacity)))
                image=Image.alpha_composite(base.convert('RGBA'),fade).convert('RGB');self.emit(image,m['time'],1,'fade',ids,m,opacity)
            m['output_end_tick']=self.tick;last=m['time']
        self.travel(last,self.end)
        # A final single frame marks the reviewed cutoff without showing post-cutoff footage.
        im,ids=self.canvas(self.end);self.emit(im,self.end,1,'cutoff',ids);im.save(self.root/'cutoff-preview.jpg',quality=94)
        self.concat.close()
        manifest=dict(run=self.n,run_id=self.idx['run_id'],video=str(self.video),resolution=[W,H],fps_timebase=FPS,variable_frame_rate=True,base_speed=SPEED,words_per_minute=200,seconds_per_word=.3,fade_seconds=.3,word_count_rule='Whitespace-delimited tokens in original, unedited message text.',order=ORDER,cutoff_elapsed=CUTOFFS[self.n],cutoff_arm=CUTOFF_ARMS[self.n],cutoff_basis='Visual review: immediately before first visible grasp-induced cube displacement; approximate to subsecond inspection precision.',start=self.start,cutoff=self.end,message_count=len(self.messages),word_count=sum(m['word_count'] for m in self.messages),output_ticks=self.tick,duration=self.tick/FPS,encoded_images=self.serial,messages=self.messages,existing_videos_modified=False)
        for name,data in [('manifest.json',manifest),('timeline.json',self.timeline),('layout.json',self.layout)]:
            (self.root/name).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
        print('PREPARED',self.n,'messages',len(self.messages),'seconds',round(self.tick/FPS,2),'images',self.serial,flush=True)

    def encode(self):
        with (self.root/'encode.log').open('w') as log:
            cmd=['ffmpeg','-n','-hide_banner','-loglevel','warning','-safe','0','-f','concat','-i',str(self.root/'frames.ffconcat'),'-an','-c:v','libx264','-preset','fast','-crf','18','-threads','4','-bf','0','-pix_fmt','yuv420p','-fps_mode','vfr','-enc_time_base','1:30','-video_track_timescale','30000','-movflags','+faststart',str(self.video)]
            subprocess.run(cmd,stdout=log,stderr=log,check=True)
        print('ENCODED',self.n,str(self.video),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--runs',type=int,nargs='+',default=[1,2,3,4,5]);p.add_argument('--prepare-only',action='store_true');args=p.parse_args()
    OUT.mkdir(exist_ok=True)
    for n in args.runs:
        b=Builder(n);b.prepare()
        if not args.prepare_only:b.encode()
