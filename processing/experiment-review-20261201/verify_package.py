import hashlib,json,subprocess,zipfile
from pathlib import Path
from html.parser import HTMLParser

root=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-review')
class Page(HTMLParser):
 def __init__(self):super().__init__();self.counts={};self.refs=[];self.anchors=[];self.ids=set()
 def handle_starttag(self,tag,attrs):
  self.counts[tag]=self.counts.get(tag,0)+1
  for key,value in attrs:
   if key=='id':self.ids.add(value)
   if key in ('src','href','poster'):
    if value.startswith('#'):self.anchors.append(value[1:])
    else:self.refs.append(value)
p=Page();p.feed((root/'index.html').read_text(encoding='utf-8'))
assert p.counts['video']==6 and p.counts['img']==10
assert all(f'run-{n}' in p.ids for n in range(1,6))
assert all((root/ref).is_file() for ref in p.refs)
assert all(anchor in p.ids for anchor in p.anchors)
videos=[]
for target in sorted({root/ref for ref in p.refs if ref.endswith('.mp4')}):
 n=int(target.name[4:6])
 source=Path('C:/Users/bmbre/Downloads/ArmFarm-repeat6-2026-11-20/chat-overlay-v4/run-06-groupchat-v4.mp4') if n==6 else Path(f'C:/Users/bmbre/Downloads/ArmFarm-opening-discussions-v2/run-{n:02}-opening-discussion-v2.mp4')
 if 'extended' in target.name:source=Path(f'C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-extended/run-{n:02}-workspace-exploration-extended.mp4')
 if '3498' in target.name:source=Path(f'C:/Users/bmbre/Downloads/ArmFarm-workspace-exploration-3498/run-{n:02}-workspace-exploration-3498.mp4')
 digest=lambda f:hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
 sha=digest(target);assert sha==digest(source)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,width,height','-of','json',str(target)]))
 videos.append(dict(file=target.name,sha256=sha,probe=probe))
archive=root.parent/'ArmFarm-experiment-review.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
 for f in [root/'index.html',*sorted({root/ref for ref in p.refs})]:z.write(f,Path(root.name)/f.relative_to(root))
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
result=dict(html=str(root/'index.html'),counts=p.counts,videos=videos,archive=str(archive),archive_bytes=archive.stat().st_size)
(root/'review/verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(dict(html=result['html'],videos=len(videos),images=10,archive=str(archive),bytes=result['archive_bytes'])))
