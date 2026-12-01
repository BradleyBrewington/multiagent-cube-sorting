import argparse,hashlib,json,subprocess
from pathlib import Path
import cv2,numpy as np

OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-topdown-composites')
def verify(n):
    manifest=json.loads((OUT/f'run-{n:02}-manifest.json').read_text())
    path=Path(manifest['video']);cap=cv2.VideoCapture(str(path));count=0;bad=[];minimum=[255.]*4
    while True:
        ok,frame=cap.read()
        if not ok:break
        assert frame.shape==(448,2560,3),frame.shape
        # Inspect every decoded camera panel, excluding all text and borders.
        for j in range(4):
            pixels=frame[70:418:12,j*640+8:(j+1)*640-8:12]
            variation=float(pixels.std());minimum[j]=min(minimum[j],variation)
            if variation<3 or pixels.max()<15:bad.append([count,j,variation])
        count+=1
    cap.release()
    assert count==manifest['output_frames'],(count,manifest['output_frames'])
    assert not bad,bad[:10]
    index=json.loads((OUT/f'run-{n:02}-source-index.json').read_text())
    last=[-1]*4;transitions=0
    for line in (OUT/f'run-{n:02}-display-timeline.jsonl').read_text().splitlines():
        r=json.loads(line)
        for j,a in enumerate(index['order']):
            k=r['source_indices'][j];assert k>=last[j]
            assert index['frames'][a][k]['t']<=r['experiment_time'] or k==0
            if k+1<len(index['frames'][a]):assert index['frames'][a][k+1]['t']>r['experiment_time']
        last=r['source_indices'];transitions+=1
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=width,height,avg_frame_rate,nb_frames','-of','json',str(path)]))
    result=dict(video=str(path),decoded_frames=count,blank_camera_panels=bad,minimum_panel_pixel_stddev=minimum,timeline_changes=transitions,monotonic_and_timestamp_correct=True,sha256=hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),ffprobe=probe)
    (OUT/f'run-{n:02}-verification.json').write_text(json.dumps(result,indent=2))
    print('VERIFIED',n,count,'frames; no panel dropouts',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('runs',nargs='+',type=int);a=p.parse_args()
    for n in a.runs:verify(n)
