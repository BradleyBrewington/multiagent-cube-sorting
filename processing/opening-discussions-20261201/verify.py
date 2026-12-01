import argparse,bisect,hashlib,json,subprocess
from pathlib import Path
import cv2,numpy as np

OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-opening-discussions')
BASE=Path('C:/Users/bmbre/Downloads/ArmFarm-topdown-composites')
def verify(n):
    root=OUT/f'run-{n:02}';m=json.loads((root/'manifest.json').read_text(encoding='utf-8'));timeline=json.loads((root/'timeline.json').read_text());layout=json.loads((root/'layout.json').read_text(encoding='utf-8'))
    video=Path(m['video']);index=json.loads((BASE/f'run-{n:02}-source-index.json').read_text());times={a:[f['t'] for f in index['frames'][a]] for a in m['order']}
    packet=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time,duration_time','-show_packets','-of','json',str(video)]))['packets']
    assert len(packet)==len(timeline),(len(packet),len(timeline))
    for r,p in zip(timeline,packet):
        assert abs(float(p['pts_time'])-r['output_start_tick']/30)<.0001,(r,p)
        assert abs(float(p['duration_time'])-r['ticks']/30)<.0001,(r,p)
        assert r['experiment_time']<=m['cutoff']
        for j,a in enumerate(m['order']):assert r['source_indices'][j]==max(0,bisect.bisect_right(times[a],r['experiment_time'])-1)
    assert all(a['experiment_time']<=b['experiment_time'] for a,b in zip(timeline,timeline[1:]))
    byid={x['id']:x for x in m['messages']}
    reading=[r for r in timeline if r['kind']=='reading']
    assert [r['message_id'] for r in reading]==list(byid)
    for r in reading:
        msg=byid[r['message_id']];assert r['ticks']==msg['word_count']*9;assert r['experiment_time']==msg['time']
        fades=[f for f in timeline if f['message_id']==msg['id'] and f['kind']=='fade']
        assert len(fades)==9 and all(f['source_indices']==r['source_indices'] and f['experiment_time']==r['experiment_time'] for f in fades)
    for l in layout:
        original=byid[l['message_id']]['text']
        assert ''.join(''.join(l['lines']).split())==''.join(original.split())
        j=m['order'].index(l['arm']);x1,y1,x2,y2=l['bounds'];assert j*640<=x1<x2<=(j+1)*640 and 480<y1<y2<=1090
        assert l['text_max_width']<=552
    cap=cv2.VideoCapture(str(video));count=0;bad=[]
    while True:
        ok,frame=cap.read()
        if not ok:break
        assert frame.shape==(1120,2560,3)
        r=timeline[count]
        for j,a in enumerate(m['order']):
            patch=frame[82:430:12,j*640+8:(j+1)*640-8:12]
            if patch.std()<3 or patch.max()<15:bad.append((count,a))
            # Inactive columns must contain no leftover text or message bubble.
            active=byid.get(r['message_id'],{}).get('arm')
            if a!=active:
                blank=frame[510:1080:12,j*640+35:(j+1)*640-35:12].astype(float)
                assert np.max(np.abs(blank-np.array([29,22,16])))<12,(count,a)
        count+=1
    cap.release();assert count==len(timeline) and not bad,(count,bad)
    result=dict(run=n,video=str(video),decoded_frames=count,duration_seconds=m['duration'],message_count=len(reading),all_reading_durations_exact=True,all_fades_and_cameras_synchronized=True,message_text_preserved=True,layout_within_sender_column=True,blank_camera_panels=bad,no_post_cutoff_footage=True,sha256=hashlib.file_digest(video.open('rb'),'sha256').hexdigest())
    (root/'verification.json').write_text(json.dumps(result,indent=2));print('VERIFIED',n,result,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('runs',type=int,nargs='+');a=ap.parse_args()
    for n in a.runs:verify(n)
