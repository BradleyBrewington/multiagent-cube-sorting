import importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
spec=importlib.util.spec_from_file_location('soccer_remote',ROOT/'validation/soccer-timelapse-20261119/remote.py');soccer=importlib.util.module_from_spec(spec);spec.loader.exec_module(soccer)
rid=json.loads((OUT/'run.json').read_text())['run_id']
code='''import json,hashlib,subprocess
from pathlib import Path
p=Path('/home/pi/arm-experiment-camera/recordings')/RID
m=json.loads((p/'recording.json').read_text());files=[]
for name in ('timelapse.mp4','recording.json','frames.jsonl','errors.jsonl','ffmpeg.log'):
 f=p/name
 if f.exists():
  with f.open('rb') as s:h=hashlib.file_digest(s,'sha256').hexdigest()
  files.append({'name':name,'bytes':f.stat().st_size,'sha256':h})
probe=None
if (p/'timelapse.mp4').exists():probe=json.loads(subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p/'timelapse.mp4')],capture_output=True,text=True,check=True).stdout)
print(json.dumps({'folder':str(p),'recording':m,'files':files,'probe':probe,'errors':(p/'errors.jsonl').read_text()[-4000:]}))
'''.replace('RID',repr(rid))
d=soccer.remote(code,timeout=90);(OUT/'timelapse-inventory.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
