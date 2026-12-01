"""Timestamp-aligned top-camera composites; never clear a panel during gaps."""
import argparse, bisect, collections, datetime as dt, hashlib, json, math, subprocess, time
from pathlib import Path
import cv2
import numpy as np

OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-topdown-composites')
ORDER=['arm-008','arm-009','arm-004','arm-003']
COLORS=[(185,215,114),(115,195,244),(225,177,191),(231,201,119)]
W,H,FPS=2560,448,30

def stamp(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def clock(t):
    t=max(0,int(t));return f'{t//3600:02}:{t//60%60:02}:{t%60:02}'

def index_run(n):
    root=OUT/'sources'/f'run-{n:02}'
    run=json.loads((root/'records/run.json').read_text(encoding='utf-8'))
    start,end=stamp(run['started_at']),stamp(run['finished_at'])
    frames={a:[] for a in ORDER};episodes=collections.Counter();photos=collections.Counter();missing=[]
    for p in sorted(root.glob('episodes/*/*/episode.json')):
        meta=json.loads(p.read_text());arm=p.parent.parent.name
        assert meta.get('pen_run_id')==run['id'],(p,meta.get('pen_run_id'))
        episodes[arm]+=1
        for line in (p.parent/'frames.jsonl').read_text().splitlines():
            row=json.loads(line);im=row.get('images',{}).get('top')
            if not im or 'offset' not in im:continue
            source=p.parent/im['file'];t=im.get('t_wall',row['t_wall'])
            assert source.exists() and im['offset']+im['length']<=source.stat().st_size
            frames[arm].append(dict(t=t,path=str(source),offset=im['offset'],length=im['length'],sha256=im['sha256'],kind='video',episode=meta['id']))
    lookup={}
    for p in (root/'gateway').rglob('*'):
        if p.is_file() and p.suffix.lower() in ('.jpg','.jpeg','.png'):
            lookup[hashlib.sha256(p.read_bytes()).hexdigest()]=p
    agent_arm={a['id']:a['arms'][0] for a in run['manifest']['config']['agents']}
    for line in (root/'records/events.jsonl').read_text(encoding='utf-8').splitlines():
        e=json.loads(line);data=e.get('data',{})
        if e.get('type')!='tool.finished' or data.get('name')!='arm_observe':continue
        result=data.get('result',{});meta=result.get('metadata',{})
        if meta.get('cam')!='top':continue
        arm=agent_arm.get(e.get('agent_id'));sha=result.get('image_sha256')
        if arm not in frames:continue
        if sha not in lookup:missing.append({'arm':arm,'sha256':sha});continue
        t=meta.get('t_wall') or stamp(e['occurred_at'])
        frames[arm].append(dict(t=t,path=str(lookup[sha]),offset=0,length=lookup[sha].stat().st_size,sha256=sha,kind='photo'))
        photos[arm]+=1
    for arm in ORDER:
        frames[arm].sort(key=lambda f:f['t'])
        assert frames[arm],f'No source images for {arm} run {n}'
        assert frames[arm][0]['t']>=start-10 and frames[arm][-1]['t']<=end+10
    d=dict(run=n,run_id=run['id'],start=start,end=end,order=ORDER,inkdraft={'document_id':'852a5db9-1556-4b7a-acf4-6c576f19df15','revision':5815},episodes=dict(episodes),photos=dict(photos),missing_photos=missing,frames=frames)
    (OUT/f'run-{n:02}-source-index.json').write_text(json.dumps(d),encoding='utf-8')
    print('INDEX',n,'episodes',dict(episodes),'photos',dict(photos),'missing photos',len(missing),'hours',(end-start)/3600,flush=True)
    return d

def decode(f,cache):
    key=(f['path'],f['offset'],f['length'])
    if key in cache:return cache[key]
    with open(f['path'],'rb') as s:s.seek(f['offset']);b=s.read(f['length'])
    assert hashlib.sha256(b).hexdigest()==f['sha256'],key
    im=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR)
    assert im is not None,key
    im=cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA)
    if len(cache)>16:cache.clear()
    cache[key]=im
    return im

def render(n,speed,index_only=False):
    index=OUT/f'run-{n:02}-source-index.json'
    d=json.loads(index.read_text(encoding='utf-8')) if index.exists() else index_run(n)
    if index_only:return
    start,end=d['start'],d['end'];total=math.ceil((end-start)/speed*FPS)
    target=OUT/f'run-{n:02}-topdown-{speed:g}x.mp4'
    log=(OUT/f'run-{n:02}-encode.log').open('w')
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','19','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=log,stdout=subprocess.DEVNULL)
    times={a:[f['t'] for f in d['frames'][a]] for a in ORDER};cache={};drawn={a:set() for a in ORDER};last_report=time.time()
    previews={0,total//4,total//2,3*total//4,total-1}
    audit=(OUT/f'run-{n:02}-display-timeline.jsonl').open('w')
    last_ids=None
    try:
        for i in range(total):
            t=min(end,start+i*speed/FPS)
            canvas=np.full((H,W,3),(24,21,18),np.uint8)
            cv2.putText(canvas,f'RUN {n:02}  /  TOP-DOWN CAMERAS', (14,25),cv2.FONT_HERSHEY_SIMPLEX,.63,(235,235,235),1,cv2.LINE_AA)
            cv2.putText(canvas,f'{speed:g}x   |   ELAPSED {clock(t-start)} / {clock(end-start)}', (1770,25),cv2.FONT_HERSHEY_SIMPLEX,.63,(235,235,235),1,cv2.LINE_AA)
            ids=[]
            for j,arm in enumerate(ORDER):
                k=max(0,bisect.bisect_right(times[arm],t)-1);f=d['frames'][arm][k];ids.append(k);drawn[arm].add(k)
                x=j*640;canvas[64:424,x:x+640]=decode(f,cache)
                cv2.putText(canvas,arm.upper()+'  /  TOP', (x+14,53),cv2.FONT_HERSHEY_SIMPLEX,.65,COLORS[j],2,cv2.LINE_AA)
                age=t-f['t']
                if age<0: status='FIRST AVAILABLE FRAME (BEFORE FIRST CAPTURE)'
                elif age>.3: status=f'HELD FRAME  |  captured +{clock(f["t"]-start)}'
                elif f['kind']=='photo':status=f'OBSERVATION PHOTO  |  +{clock(f["t"]-start)}'
                else:status=f'RECORDED VIDEO  |  +{clock(f["t"]-start)}'
                cv2.putText(canvas,status,(x+12,441),cv2.FONT_HERSHEY_SIMPLEX,.43,(215,215,215),1,cv2.LINE_AA)
                if j:cv2.line(canvas,(x,32),(x,447),(55,55,55),2)
            if ids!=last_ids:
                audit.write(json.dumps({'output_frame':i,'experiment_time':t,'source_indices':ids})+'\n');last_ids=ids
            if i in previews:cv2.imwrite(str(OUT/f'run-{n:02}-preview-{i:06}.jpg'),canvas)
            proc.stdin.write(canvas.tobytes())
            if time.time()-last_report>25:
                print('RENDER',n,round(i/total*100,1),'%',flush=True);last_report=time.time()
        proc.stdin.close();code=proc.wait()
        assert code==0,(target,code)
    finally:
        audit.close();log.close()
        if proc.poll() is None:proc.kill()
    info={k:v for k,v in d.items() if k!='frames'}
    info.update(video=str(target),speed=speed,fps=FPS,output_frames=total,duration=total/FPS,resolution=[W,H],source_frames={a:len(d['frames'][a]) for a in ORDER},displayed_source_frames={a:len(drawn[a]) for a in ORDER},hold_behavior='Latest available top-camera image; first available image before first capture; last image held through run finish; timestamped observation photos included.')
    (OUT/f'run-{n:02}-manifest.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    print('DONE',n,str(target),total,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--runs',type=int,nargs='+',default=[1,2,3,4,5]);ap.add_argument('--speed',type=float,default=60);ap.add_argument('--index-only',action='store_true');args=ap.parse_args()
    for n in args.runs:render(n,args.speed,args.index_only)
