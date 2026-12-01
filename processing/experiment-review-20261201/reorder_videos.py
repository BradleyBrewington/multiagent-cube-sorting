"""Reorder intact camera/message columns while preserving title and clock."""
import hashlib,json,subprocess,argparse
from pathlib import Path
from PIL import Image

OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-3498')
ORDER=['arm-003','arm-004','arm-009','arm-008']
def inputs(n):
 if n in (1,2):
  base=Path('C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-extended')
  return base/f'run-{n:02}-workspace-exploration-extended.mp4',base/f'run-{n:02}',base/f'run-{n:02}/message-001-preview.jpg'
 base=Path('C:/Users/bmbre/Downloads/ArmFarm-opening-discussions-v2')
 return base/f'run-{n:02}-opening-discussion-v2.mp4',base/f'run-{n:02}',Path(f'C:/Users/bmbre/Downloads/ArmFarm-opening-discussions/run-{n:02}/message-001-preview.jpg')
def rearrange(im):
 result=im.copy()
 for j in range(4):result.paste(im.crop(((3-j)*640,42,(4-j)*640,1120)),(j*640,42))
 return result
def build(n):
 src,metadata,poster=inputs(n);root=OUT/f'run-{n:02}';root.mkdir(parents=True,exist_ok=True)
 target=OUT/f'run-{n:02}-workspace-exploration-3498.mp4';assert not target.exists(),target
 manifest=json.loads((metadata/'manifest.json').read_text(encoding='utf-8'))
 sha=hashlib.file_digest(src.open('rb'),'sha256').hexdigest()
 graph='[0:v]split=5[h][a][b][c][d];[h]crop=2560:42:0:0[top];[a]crop=640:1078:0:42[a0];[b]crop=640:1078:640:42[b0];[c]crop=640:1078:1280:42[c0];[d]crop=640:1078:1920:42[d0];[d0][c0][b0][a0]hstack=inputs=4[body];[top][body]vstack=inputs=2[out]'
 cmd=['ffmpeg','-n','-hide_banner','-loglevel','warning','-stats_period','5','-progress',str(root/'progress.txt'),'-threads','4','-i',str(src),'-filter_complex_threads','4','-filter_complex',graph,'-map','[out]','-an','-c:v','h264_amf','-usage','transcoding','-quality','quality','-rc','cqp','-qp_i','18','-qp_p','20','-bf','0','-g','30','-profile:v','high','-pix_fmt','yuv420p','-r','30','-fps_mode','cfr','-video_track_timescale','30000','-movflags','+faststart',str(target)]
 print('ENCODING',n,'seconds',manifest['duration'],flush=True)
 with (root/'encode.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=log,check=True)
 rearrange(Image.open(poster).convert('RGB')).save(root/'poster.jpg',quality=95)
 manifest.update(video=str(target),order=ORDER,source_video=str(src),source_sha256=sha,source_metadata=str(metadata),column_order=[3,2,1,0],preserved_header_height=42,video_mirrored=False)
 (root/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
 print('ENCODED',n,flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('runs',nargs='+',type=int);args=ap.parse_args();OUT.mkdir(exist_ok=True)
 for n in args.runs:build(n)
