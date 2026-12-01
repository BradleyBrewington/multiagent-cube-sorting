import importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
spec=importlib.util.spec_from_file_location('soccer_remote',ROOT/'validation/soccer-timelapse-20261119/remote.py');soccer=importlib.util.module_from_spec(spec);spec.loader.exec_module(soccer)
rid=json.loads((OUT/'run.json').read_text())['run_id']
code="import json,time,subprocess\nfrom pathlib import Path\nrid="+repr(rid)+"\np=Path('/home/pi/arm-experiment-camera/recordings')/rid\nd=json.loads((p/'recording.json').read_text())\nassert d['state']=='recording' and d.get('frames',0)>2\nassert time.time()-(p/'recording.json').stat().st_mtime<5\nassert not (p/'errors.jsonl').read_text().strip()\nassert subprocess.run(['systemctl','is-active','--quiet','arm-experiment-timelapse@'+rid]).returncode==0\nprint(json.dumps(d))"
d=soccer.remote(code);(OUT/'timelapse-verification.json').write_text(json.dumps(d,indent=2))
ready=json.loads((OUT/'ready.json').read_text());ready.update(state='running',run_id=rid);ready['timelapse']['production_recording_started']=True
(OUT/'ready.json').write_text(json.dumps(ready,indent=2));print(json.dumps({'state':d['state'],'frames':d['frames'],'last_frame_at_utc':d['last_frame_at_utc']}))
