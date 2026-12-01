import bisect,hashlib,json,subprocess,time,zipfile,shutil
from pathlib import Path
import cv2,numpy as np
from PIL import Image

OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-opening-discussions-v2')
OLD=Path('C:/Users/bmbre/Downloads/ArmFarm-opening-discussions')

def verify(n):
    root=OUT/f'run-{n:02}';m=json.loads((root/'manifest.json').read_text(encoding='utf-8'));rows=json.loads((root/'timeline.json').read_text());video=Path(m['video'])
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,avg_frame_rate,nb_frames,width,height:format=duration','-of','json',str(video)]))
    s=info['streams'][0];assert s['avg_frame_rate']==s['r_frame_rate']=='30/1',s
    assert int(s['nb_frames'])==m['output_ticks'],s
    assert abs(float(info['format']['duration'])-m['duration'])<.001
    packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,duration,flags','-of','json',str(video)]))['packets']
    assert len(packets)==m['output_ticks']
    for i,p in enumerate(packets):assert p['pts']==i*1000 and p['duration']==1000,(i,p)
    keys=[i for i,p in enumerate(packets) if 'K' in p['flags']];max_gap=max(b-a for a,b in zip(keys,keys[1:]));assert max_gap<=30,max_gap
    starts=[r['output_start_tick'] for r in rows];msg={x['id']:x for x in m['messages']}
    readings=[r for r in rows if r['kind']=='reading'];assert len(readings)==m['message_count']
    for r in readings:assert r['ticks']==msg[r['message_id']]['word_count']*9
    # Random-access decoding deliberately visits reading holds out of timeline order.
    targets=[]
    for r in readings:targets.extend([r['output_start_tick'],r['output_start_tick']+r['ticks']//2,r['output_start_tick']+r['ticks']-1])
    for r in rows:
        if r['kind']=='advance_with_message':targets.append(r['output_start_tick'])
    if n==1:targets.extend([211*30,221*30,223*30])
    targets=sorted(set(targets));targets=targets[::2]+list(reversed(targets[1::2]))
    cap=cv2.VideoCapture(str(video));errors=[];cache={}
    for tick in targets:
        cap.set(cv2.CAP_PROP_POS_FRAMES,tick);ok,im=cap.read();assert ok,(n,tick)
        r=rows[bisect.bisect_right(starts,tick)-1];assert r['message_id'] is not None,(n,tick)
        key=r['image']
        if key not in cache:
            if len(cache)>8:cache.clear()
            cache[key]=cv2.imread(key)
        expected=cache[key]
        j=m['order'].index(msg[r['message_id']]['arm'])
        crop=(slice(495,1090),slice(j*640+20,(j+1)*640-20))
        mae=float(np.abs(im[crop].astype(np.float32)-expected[crop].astype(np.float32)).mean());errors.append(mae)
        assert mae<5,(n,tick,mae)
        # Visible text/bubble must survive seeks through the entire reading interval.
        assert im[crop].std()>8,(n,tick,'missing bubble')
        if n==1 and tick in (211*30,221*30,223*30):cv2.imwrite(str(root/f'seek-{tick//30}s.jpg'),im)
    cap.release()
    result=dict(run=n,video=str(video),constant_fps=30,frames=len(packets),all_packet_timestamps_regular=True,max_keyframe_gap_frames=max_gap,random_seek_checks=len(targets),maximum_message_image_error=max(errors),all_messages_present_after_random_seeks=True,reading_durations_exact=True,duration=m['duration'],sha256=hashlib.file_digest(video.open('rb'),'sha256').hexdigest(),validation_limit='File-level decoding and random seeking checked; Windows Media Player UI automation unavailable in this session.')
    (root/'verification.json').write_text(json.dumps(result,indent=2));print('VERIFIED CFR',n,'seek checks',len(targets),flush=True)

if __name__=='__main__':
    deadline=time.monotonic()+2400
    for n in range(1,6):
        video=OUT/f'run-{n:02}-opening-discussion-v2.mp4'
        while True:
            if video.exists():
                p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(video)],capture_output=True)
                if p.returncode==0:break
            if time.monotonic()>deadline:raise TimeoutError(str(video))
            time.sleep(3)
        verify(n)
    preserved=[]
    for p in OLD.glob('run-*/verification.json'):
        v=json.loads(p.read_text());video=Path(v['video']);sha=hashlib.file_digest(video.open('rb'),'sha256').hexdigest();assert sha==v['sha256'];preserved.append(dict(video=str(video),sha256=sha,unchanged=True))
    (OUT/'previous-versions-preserved.json').write_text(json.dumps(preserved,indent=2))
    (OUT/'README.txt').write_text('OPENING DISCUSSIONS V2 - CONSTANT FRAME RATE\n\nFive corrected MP4s, 30 frames/second with a keyframe at least every second.\nReading holds contain ordinary repeated frames. Fades are encoded into individual frames.\nMessages remain visible during transitions until the fade immediately before the next message.\nCamera order, original chat, 200-wpm reading durations, experiment timestamps, and cutoffs are preserved.\nEarlier videos are unchanged. Use the files ending in -v2.mp4.\n\nAll packet timestamps and frame durations checked. Every message checked after random seeks\nat the beginning, middle, and end of its reading hold. Windows Media Player UI was not automated.\n',encoding='utf-8')
    scripts=OUT/'build-scripts';scripts.mkdir(exist_ok=True)
    for name in ['fix_cfr.py','verify_cfr.py']:shutil.copy2(Path(__file__).with_name(name),scripts/name)
    archive=OUT.parent/'ArmFarm-opening-discussions-v2-runs-01-to-05.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as z:
        for p in sorted(OUT.glob('*.mp4'))+list(OUT.glob('*.txt'))+list(OUT.glob('*.json'))+list(OUT.glob('run-*/manifest.json'))+list(OUT.glob('run-*/verification.json')):z.write(p,p.relative_to(OUT))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    print('PACKAGE',str(archive),archive.stat().st_size,flush=True)
