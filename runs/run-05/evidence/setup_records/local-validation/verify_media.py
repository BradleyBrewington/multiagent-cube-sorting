import hashlib,json,subprocess
from pathlib import Path
P=Path('C:/Users/bmbre/Downloads/ArmFarm-experiment-2026-11-20-repeat5-raw')
for root in (P,P/'verification_attempt'):
 folder=root/'soccer_camera';meta=json.loads((folder/'recording.json').read_text());rows=[json.loads(l) for l in (folder/'frames.jsonl').read_text().splitlines()]
 assert meta['state']=='completed' and len(rows)==meta['frames']
 for row in rows:
  path=folder/row['path'];assert path.stat().st_size==row['bytes'];assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
 probe=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration','-of','json',str(folder/'timelapse.mp4')],capture_output=True,text=True,check=True)
 info=json.loads(probe.stdout);assert int(info['streams'][0]['nb_read_frames'])==len(rows)
 decode=subprocess.run(['ffmpeg','-v','error','-i',str(folder/'timelapse.mp4'),'-f','null','-'],capture_output=True,text=True,check=True);assert not decode.stderr.strip(),decode.stderr
 report={'recording':meta,'source_jpeg_hashes_verified':len(rows),'ffprobe':info,'full_video_decode_exit_code':decode.returncode,'full_video_decode_errors':decode.stderr}
 (root/'records/media_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps({'package':str(root),'frames_verified':len(rows),'video_decoded':True}),flush=True)
