import os,sys,json,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json');sys.path.insert(0,str(ROOT))
from rental.guest_remote import remote
arm=sys.argv[1];episodes=[]
for f in OUT.glob(arm+'-*-result.json'):
 try:
  v=json.loads(json.loads(f.read_text())['out']);episode=v.get('recording_closed',{}).get('episode')
  if episode:episodes.append(episode)
 except Exception:pass
code='''import json,base64
from pathlib import Path
out=[]
for episode in EPISODES:
 p=Path('/var/lib/armfarm/stations/armfarm/episodes/completed')/episode
 rows=[json.loads(line) for line in (p/'frames.jsonl').read_text().splitlines()];row=rows[-1];im=row['images']['top']
 with (p/im['file']).open('rb') as f:f.seek(im['offset']);image=base64.b64encode(f.read(im['length'])).decode()
 meta=json.loads((p/'episode.json').read_text())
 out.append({'episode':episode,'joints':dict(zip(meta['joint_names'],row['observation.state'])),'image':image,'image_metadata':im})
print(json.dumps(out))'''.replace('EPISODES',ascii(episodes))
v=remote(arm,code,timeout=45,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
folder=OUT/'calibration'/arm;folder.mkdir(parents=True,exist_ok=True)
for sample in v:(folder/(sample['episode']+'.jpg')).write_bytes(base64.b64decode(sample.pop('image')))
(folder/'samples.json').write_text(json.dumps(v,indent=2));print(json.dumps({'arm':arm,'samples':len(v),'folder':str(folder)}))
