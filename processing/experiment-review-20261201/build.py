import hashlib,html,json,math,re,shutil,subprocess
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont

OUT=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-review')
ASSETS=OUT/'assets';ASSETS.mkdir(exist_ok=True)
ORDER=['arm-003','arm-004','arm-009','arm-008']
COLORS=[(119,201,231),(191,177,225),(244,195,115),(114,215,185)]
# Cube identities checked against the visible numerals and the associated groupchat.
# Source coordinates are local to each camera view in the original 008/009/004/003 order.
POINTS={
 (1,'start'):[[(2,263,209)],[(3,315,197)],[(4,320,291),(1,10,258)],[(1,326,182),(4,629,218)]],
 (2,'start'):[[(2,325,217)],[(4,328,209)],[(1,315,287)],[(3,272,188),(1,629,210)]],
 (3,'start'):[[(1,335,204)],[(3,251,169)],[(2,322,281),(4,8,273)],[(4,311,203),(2,629,208)]],
 (4,'start'):[[(2,327,221)],[(4,295,181)],[(1,357,243),(3,24,240)],[(3,346,162),(1,629,187)]],
 (5,'start'):[[(2,291,227)],[(1,298,209)],[(4,388,234)],[(3,250,194)]],
 (1,'end'):[[(4,7,198)],[(2,195,186),(3,317,190),(4,441,177)],[(1,8,255)],[(1,325,185)]],
 (2,'end'):[[(2,9,224)],[(2,146,64),(4,328,209)],[(1,168,262),(3,423,263),(2,605,135)],[(3,516,101),(1,537,192)]],
 (3,'end'):[[(4,329,220)],[(3,251,169)],[(2,322,281),(1,7,280)],[(1,315,218),(2,630,211)]],
 (4,'end'):[[],[(2,93,151),(4,295,181)],[(3,146,220),(2,596,211)],[(1,232,173),(3,501,143)]],
 (5,'end'):[[(2,330,234)],[(1,370,199)],[(4,446,245),(3,8,275)],[(3,313,201)]]}
# Reorder whole views and their annotations without mirroring the camera images.
POINTS={key:list(reversed(views)) for key,views in POINTS.items()}

def intersects(a,b,pad=6):return a[0]<b[2]+pad and a[2]>b[0]-pad and a[1]<b[3]+pad and a[3]>b[1]-pad
audit=[]
for n in range(1,6):
 for moment in ('start','end'):
  canvas=Image.new('RGB',(2560,408),(16,22,29));dr=ImageDraw.Draw(canvas)
  for j,arm in enumerate(ORDER):
   src=cv2.imread(str(OUT/'review'/f'run-{n:02}-{moment}-{arm}.png'));im=Image.fromarray(cv2.cvtColor(src,cv2.COLOR_BGR2RGB));canvas.paste(im,(640*j,48))
   dr.text((640*j+16,12),arm.upper(),font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',25),fill=COLORS[j])
   hsv=cv2.cvtColor(src,cv2.COLOR_BGR2HSV);red=(((hsv[:,:,0]<14)|(hsv[:,:,0]>168))&(hsv[:,:,1]>125)&(hsv[:,:,2]>80)).astype(np.uint8)*255
   gray=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY);blocked=((gray<100)|(red>0)).astype(np.uint8);blocked=cv2.dilate(blocked,np.ones((9,9),np.uint8))
   contours,_=cv2.findContours(red,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);contours=[c for c in contours if cv2.contourArea(c)>35]
   boxes=[]
   for number,cx,cy in POINTS[n,moment][j]:
    contour=min(contours,key=lambda c:abs(cv2.pointPolygonTest(c,(float(cx),float(cy)),True)))
    bx,by,bw,bh=cv2.boundingRect(contour);cube=(bx,by,bx+bw,by+bh)
    choices=[]
    for dx in (-85,85,-110,110,0,-145,145):
     for dy in (35,60,-40,85,-70,0):
      x=int(cx+dx-20);y=int(cy+dy-17);box=(x,y,x+40,y+34)
      if x<8 or y<8 or x+40>632 or y+34>352:continue
      if any(intersects(box,b) for b in boxes) or intersects(box,cube,8):continue
      blocked_ratio=float(blocked[y:y+34,x:x+40].mean())
      if blocked_ratio>.02:continue
      choices.append((math.hypot(dx,dy)+(0 if dx<0 else 6),box))
    assert choices,(n,moment,arm,number)
    _,box=min(choices);boxes.append(box);x1,y1,x2,y2=box
    center=((x1+x2)/2,(y1+y2)/2)
    # Lead to the nearest boundary of the visible cube, leaving its face uncovered.
    pts=contour[:,0,:];dist=((pts[:,0]-center[0])**2+(pts[:,1]-center[1])**2);tx,ty=pts[np.argmin(dist)]
    sx=min(max(tx,x1),x2);sy=min(max(ty,y1),y2)
    line=[(j*640+sx,48+sy),(j*640+int(tx),48+int(ty))]
    dr.line(line,fill='white',width=6);dr.line(line,fill=(15,20,25),width=2)
    rect=(j*640+x1,48+y1,j*640+x2,48+y2);dr.rectangle(rect,fill=(255,255,252),outline=(15,20,25),width=2)
    dr.text((j*640+(x1+x2)/2,48+(y1+y2)/2),str(number),font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',27),anchor='mm',fill=(12,18,23))
    audit.append(dict(run=n,condition=moment,arm=arm,cube=number,cube_bounds=cube,label_bounds=box,leader=line))
   if j:dr.line([(j*640,0),(j*640,408)],fill=(52,61,70),width=2)
  canvas.save(ASSETS/f'run-{n:02}-{moment}.jpg',quality=97,subsampling=0)

videos=[(Path('C:/Users/bmbre/Downloads/ArmFarm-repeat6-2026-11-20/chat-overlay-v4/run-06-groupchat-v4.mp4'),'run-06-groupchat.mp4')]
video_names={}
for n in range(1,6):
 extended=Path(f'C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-extended/run-{n:02}-workspace-exploration-extended.mp4')
 reordered=Path(f'C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-3498/run-{n:02}-workspace-exploration-3498.mp4')
 if reordered.exists() and (reordered.parent/f'run-{n:02}/verification.json').exists():
  video_names[n]=f'run-{n:02}-orientation-3498.mp4';videos.append((reordered,video_names[n]))
 elif n in (1,2) and extended.exists():
  video_names[n]=f'run-{n:02}-orientation-extended.mp4';videos.append((extended,video_names[n]))
 else:
  video_names[n]=f'run-{n:02}-orientation.mp4';videos.append((Path(f'C:/Users/bmbre/Downloads/ArmFarm-opening-discussions-v2/run-{n:02}-opening-discussion-v2.mp4'),video_names[n]))
for src,name in videos:
 target=ASSETS/name
 if not target.exists():shutil.copy2(src,target)
 assert target.stat().st_size==src.stat().st_size
 if name.startswith('run-06'):
  poster=ASSETS/'run-06-poster.jpg'
  if not poster.exists():subprocess.run(['ffmpeg','-n','-v','error','-ss','5','-i',str(target),'-frames:v','1',str(poster)],check=True)
 else:
  n=int(name[4:6]);preview=Path(f'C:/Users/bmbre/Downloads/ArmFarm-opening-discussions/run-{n:02}/message-001-preview.jpg')
  if 'extended' in name:preview=Path(f'C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-extended/run-{n:02}/message-001-preview.jpg')
  if '3498' in name:preview=Path(f'C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-3498/run-{n:02}/poster.jpg')
  shutil.copy2(preview,ASSETS/f'run-{n:02}-orientation-poster.jpg')

parts=['''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ArmFarm · Runs 1–5</title>
<style>
*{box-sizing:border-box}html{color-scheme:light;scroll-padding-top:72px}body{margin:0;background:#f5f4f1;color:#18212b;font:16px/1.4 Arial,Helvetica,sans-serif}main{width:min(100% - 48px,1800px);margin:20px auto 48px}figure{margin:0}figcaption{font-size:13px;margin:8px 0 0;color:#384451}h1{font-size:24px;font-weight:600;margin:0 0 16px;letter-spacing:-.02em}section{border-top:1px solid #cbd0d3;padding-top:20px;margin-top:28px}img,video{display:block;width:100%;height:auto;background:#10161d}video{max-height:72vh;object-fit:contain}.overview{max-width:1050px;margin:0 auto 24px}.orientation{max-width:1100px;margin:0 auto}.configurations{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-bottom:20px}.still a{display:block;cursor:zoom-in}.run-nav{position:sticky;top:0;z-index:10;display:flex;justify-content:center;gap:6px;padding:9px 12px;background:#f5f4f1f5;border-bottom:1px solid #d6dadd;backdrop-filter:blur(8px)}.run-nav a{padding:6px 13px;border-radius:5px;color:#384451;text-decoration:none;font-size:13px;white-space:nowrap}.run-nav a:hover,.run-nav a:focus-visible{background:#e3e7e9;color:#18212b}a:focus-visible,video:focus-visible{outline:3px solid #2781b6;outline-offset:4px}@media(max-width:700px){main{width:calc(100% - 24px);margin-top:14px}.configurations{grid-template-columns:1fr;gap:16px}h1{font-size:22px}section{margin-top:24px;padding-top:18px}.run-nav{gap:0;padding:7px 4px}.run-nav a{padding:6px 9px;font-size:12px}}@media print{.run-nav{display:none}video{max-height:400px}section{break-before:page}figure{break-inside:avoid}}
</style></head><body><nav class="run-nav" aria-label="Runs"><a href="#run-6">Run 6</a><a href="#run-1">Run 1</a><a href="#run-2">Run 2</a><a href="#run-3">Run 3</a><a href="#run-4">Run 4</a><a href="#run-5">Run 5</a></nav><main>
<figure class="overview" id="run-6"><video controls playsinline preload="metadata" poster="assets/run-06-poster.jpg" aria-label="Run 6 timelapse with groupchat"><source src="assets/run-06-groupchat.mp4" type="video/mp4"></video><figcaption>Run 6 · Timelapse and groupchat</figcaption></figure>''']
for n in range(1,6):
 start_label='Starting configuration · after cube 1/4 swap' if n==1 else 'Starting configuration'
 parts.append(f'''<section id="run-{n}"><h1>Run {n}</h1><div class="configurations">
<figure class="still"><a href="assets/run-{n:02}-start.jpg" target="_blank"><img src="assets/run-{n:02}-start.jpg" width="2560" height="408" alt="Run {n} starting configuration" loading="lazy"></a><figcaption>Figure {n}a. {start_label}</figcaption></figure>
<figure class="still"><a href="assets/run-{n:02}-end.jpg" target="_blank"><img src="assets/run-{n:02}-end.jpg" width="2560" height="408" alt="Run {n} final recorded configuration" loading="lazy"></a><figcaption>Figure {n}b. Final configuration · last recorded views</figcaption></figure>
</div><figure class="orientation"><video controls playsinline preload="metadata" poster="assets/run-{n:02}-orientation-poster.jpg" aria-label="Run {n} workspace orientation and planning"><source src="assets/{video_names[n]}" type="video/mp4"></video><figcaption>Figure {n}c. Workspace orientation and planning</figcaption></figure></section>''')
parts.append('''</main><script>document.querySelectorAll('video').forEach(v=>v.addEventListener('play',()=>document.querySelectorAll('video').forEach(other=>{if(other!==v)other.pause()})));</script></body></html>''')
page=OUT/'index.html'
if page.exists():
 # The page may contain results, charts, writeups, or layout edits from other work.
 # A media rebuild must update only the video sources, never regenerate that page.
 current=page.read_text(encoding='utf-8')
 updated=re.sub(r'src="assets/run-(0[1-5])-orientation[^"/]*\.mp4"',
                lambda match:f'src="assets/{video_names[int(match[1])]}"',current)
 if updated!=current:
  import datetime
  backup=OUT/'review'/('index-before-media-update-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html')
  backup.write_text(current,encoding='utf-8')
  page.write_text(updated,encoding='utf-8')
else:
 page.write_text('\n'.join(parts),encoding='utf-8')
(OUT/'review/annotation-audit.json').write_text(json.dumps(audit,indent=2,default=int))
print(json.dumps({'html':str(OUT/'index.html'),'images':10,'videos':6,'cube_labels':len(audit)}))
