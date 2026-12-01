"""Build CFR replacements from the original lossless frames; preserve earlier exports."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
from PIL import Image

OLD=Path('C:/Users/bmbre/Downloads/ArmFarm-opening-discussions')
OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-opening-discussions-v2')
BG=(16,22,29)

def build(n):
    root=OUT/f'run-{n:02}';root.mkdir(parents=True,exist_ok=True)
    frames=root/'frames';frames.mkdir(exist_ok=True)
    src=OLD/f'run-{n:02}'
    original=json.loads((src/'timeline.json').read_text())
    m=json.loads((src/'manifest.json').read_text(encoding='utf-8'))
    target=OUT/f'run-{n:02}-opening-discussion-v2.mp4'
    assert not target.exists(),target
    timeline=[];tick=0;serial=0
    concat=(root/'frames.ffconcat').open('w',encoding='utf-8');concat.write('ffconcat version 1.0\n')
    def emit(r,image=None,**changes):
        nonlocal tick,serial
        row=dict(r,**changes);row['output_start_tick']=tick
        if image is not None:
            path=frames/f'{serial:06}.png';image.save(path,compress_level=1);row['image']=str(path)
        path=Path(row['image'])
        concat.write(f"file '{path.as_posix()}'\noption framerate 30\nduration {row['ticks']/30:.9f}\n")
        timeline.append(row);tick+=row['ticks'];serial+=1
    reads=[i for i,r in enumerate(original) if r['kind']=='reading']
    for row in original[:reads[0]]:emit(row)
    for number,pos in enumerate(reads):
        reading=original[pos];msg=m['messages'][number];msg['output_start_tick']=tick
        emit(reading)
        bubble=Image.open(reading['image']).convert('RGB').crop((0,480,2560,1120))
        nextpos=reads[number+1] if number+1<len(reads) else len(original)
        span=original[pos+1:nextpos]
        advances=[r for r in span if r['kind']=='advance']
        for r in advances:
            im=Image.open(r['image']).convert('RGB');im.paste(bubble,(0,480))
            emit(r,im,kind='advance_with_message',message_id=msg['id'],alpha=1)
        # Fade immediately before the next message, after advancing the cameras.
        endpoint=original[nextpos] if nextpos<len(original) else original[-1]
        clean=Image.open(endpoint['image']).convert('RGB');clean.paste(BG,(0,480,2560,1120))
        for k in range(9):
            alpha=(8-k)/9;im=clean.copy();im.paste(Image.blend(Image.new('RGB',bubble.size,BG),bubble,alpha),(0,480))
            emit(endpoint,im,ticks=1,kind='fade',message_id=msg['id'],alpha=alpha)
        msg['output_end_tick']=tick
        if number==len(reads)-1:
            for r in span:
                if r['kind']=='cutoff':emit(r)
    concat.close()
    assert tick==m['output_ticks'],(tick,m['output_ticks'])
    m.update(video=str(target),variable_frame_rate=False,frame_rate=30,encoded_frames=tick,source_version=str(src),transition_behavior='Keep current message visible during inter-message advance; fade immediately before next message.',encoder='h264_amf',keyframe_interval_frames=30)
    (root/'manifest.json').write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding='utf-8')
    (root/'timeline.json').write_text(json.dumps(timeline,indent=2))
    print('PREPARED CFR',n,'frames',tick,flush=True)
    with (root/'encode.log').open('w') as log:
        cmd=['ffmpeg','-n','-hide_banner','-loglevel','warning','-safe','0','-f','concat','-i',str(root/'frames.ffconcat'),'-vf','fps=30:round=near','-frames:v',str(tick),'-an','-c:v','h264_amf','-usage','transcoding','-quality','quality','-rc','cqp','-qp_i','18','-qp_p','20','-bf','0','-g','30','-profile:v','high','-pix_fmt','yuv420p','-r','30','-fps_mode','cfr','-video_track_timescale','30000','-movflags','+faststart',str(target)]
        subprocess.run(cmd,stdout=log,stderr=log,check=True)
    print('ENCODED CFR',n,str(target),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('runs',type=int,nargs='+');args=ap.parse_args()
    for n in args.runs:build(n)
