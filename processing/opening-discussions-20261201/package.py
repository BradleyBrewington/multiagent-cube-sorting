import hashlib,json,shutil,subprocess,time,zipfile
from pathlib import Path
from verify import verify,OUT,BASE

deadline=time.monotonic()+1200
for n in range(1,6):
    video=OUT/f'run-{n:02}-opening-discussion.mp4'
    while True:
        if video.exists():
            p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(video)],capture_output=True)
            if p.returncode==0:break
        if time.monotonic()>deadline:raise TimeoutError(str(video))
        time.sleep(3)
    if not (OUT/f'run-{n:02}/verification.json').exists():verify(n)

files=[];summary=[]
for n in range(1,6):
    root=OUT/f'run-{n:02}';m=json.loads((root/'manifest.json').read_text(encoding='utf-8'));summary.append({k:m[k] for k in ('run','video','duration','message_count','word_count','cutoff_elapsed')})
    files.extend([Path(m['video']),root/'manifest.json',root/'verification.json'])
    chat=root/'included-groupchat.txt'
    with chat.open('w',encoding='utf-8') as f:
        for msg in m['messages']:f.write(f'#{msg["sequence"]} | {msg["arm"]} | +{msg["elapsed"]:.3f}s\n{msg["text"]}\n\n')
    files.append(chat)

(OUT/'README.txt').write_text('OPENING DISCUSSIONS - RUNS 1 THROUGH 5\n\nCamera order: 008 | 009 | 004 | 003 (InkDraft layout).\nOne original groupchat message at a time, under the sending arm.\nReading time: 0.3 seconds per whitespace-delimited word (200 words/minute).\nEach message remains fully visible for its reading time, then fades for 0.3 seconds.\nAll four views and the experiment clock pause at the original message timestamp.\nBetween messages, experiment time advances at 60x.\nVideos end at the reviewed beginning of the first agent-caused cube displacement.\nCutoff estimates are based on visual inspection of the first grasp sequence.\nRun 1 includes the discussion of an earlier externally changed cube arrangement.\nTop-camera video and observation photos retain the existing last-frame-hold behavior.\nOriginal videos are preserved; SHA-256 hashes were checked.\n\nThese MP4s use variable frame durations to hold reading frames without needless duplicates.\nThe visible clock is the original experiment clock (CST), not playback time.\nNo message text has been rewritten or summarized.\n',encoding='utf-8')
(OUT/'index.json').write_text(json.dumps(summary,indent=2))
scripts=OUT/'build-scripts';scripts.mkdir(exist_ok=True)
for p in Path(__file__).parent.glob('*.py'):shutil.copy2(p,scripts/p.name)
files.extend([OUT/'README.txt',OUT/'index.json',OUT/'original-videos-preserved.json'])
target=OUT.parent/'ArmFarm-opening-discussions-runs-01-to-05.zip'
with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
    for p in files:z.write(p,p.relative_to(OUT).as_posix())
with zipfile.ZipFile(target) as z:assert z.testzip() is None
print(json.dumps({'archive':str(target),'bytes':target.stat().st_size,'runs':summary}),flush=True)
