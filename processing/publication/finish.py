from pathlib import Path
import json,re,shutil,hashlib,zipfile,html
S=Path(__file__).parent;R=Path(r'C:\dev\multiagent-cube-sorting');D=Path(r'C:\Users\bmbre\Downloads');REPORT=D/'ArmFarm-experiment-review'
URL='https://github.com/BradleyBrewington/multiagent-cube-sorting';RELEASE=URL+'/releases/download/experiment-data-v1/'
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def cp(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
index=json.loads((R/'data/run-index.json').read_text());arms=['arm-003','arm-004','arm-009','arm-008']
starts=['4, 1, 3, 2 → 1, 4, 3, 2 (operator swap)','3, 1, 4, 2','4, 2, 3, 1','3, 1, 4, 2','3, 4, 1, 2','3, 4, 1, 2'];ends=['1, 2, 3, 4','1, 3, 2, 4','1, 2, 3, 4','1, 3, 2, 4','3, 4, 1, 2','1, 2, 3, 4']
outcomes=['Sorted','Incomplete; stopped','Sorted; arm-008 parking fault','Incomplete','Moved cubes sequentially; did not sort the row','Sorted']
readme='''# Multiagent Cube Sorting

Preliminary benchmarks for AI embodiment with a focus on coordination.

Six physical cube-sorting experiments conducted November 18–20, 2026, with four GPT-6-Astra agents, one per robot arm. This repository preserves saved experimental records, launch evidence, groupchat, provider/agent events, saved reasoning summaries, tool activity, calibration, and preliminary results.

Physical arm order, **left to right: 003 → 004 → 009 → 008**. Arm IDs are stable identifiers; they are not cube numbers. Historical source manifests may use a different display order; they are retained as evidence.

## Browse the records

- [Starting state and coverage](STARTING_STATE.md)
- [Six runs and agent indexes](runs/README.md)
- [Machine-readable run index](data/run-index.json)
- [Original chat exports, including additional launches](data/original-chat-exports/)
- [Report HTML with figures, graphs, writeups, and linked videos](report/index.html)
- [Downloadable recordings and full archived workspaces](MEDIA.md)
- [Provenance and data limitations](PROVENANCE.md)

## Runs

Orders below use the corrected physical layout. Outcomes are the existing experiment review's classifications, not a new independent scoring procedure. Final camera views can have different capture times.

| Run | Initial cube order | Final cube order | Outcome | Groupchat messages |
| --- | --- | --- | --- | ---: |
'''
for i,row in enumerate(index,1):readme+=f'| [Run {i:02}](runs/run-{i:02}/) | {starts[i-1]} | {ends[i-1]} | {outcomes[i-1]} | [{row["groupchat_messages"]}](runs/run-{i:02}/groupchat.txt) |\n'
readme+='''
## Data layout

Each `runs/run-XX/` includes the run configuration, verbatim groupchat in text and JSONL, and `agents/arm-XXX/` with:

- `configuration.json`: saved per-agent configuration.
- `starting-state/`: measured preflight, launch inventory when available, hash-matched original files, and a recovery manifest.
- `reasoning.txt` and `reasoning.jsonl`: the reasoning summaries actually saved by the provider integration.
- `provider-events.jsonl`: saved model/provider records, including reasoning, outputs and tool calls.
- `tool-events.jsonl`: tool start/finish/failure records.
- `events.jsonl`: all saved events attributed to that agent.

`evidence/` retains launch/cleanup records, runtime source, indexes and operational changes. Full collected workspaces, camera episodes, observations and run-wide event streams are in release ZIPs. They include scripts the agents wrote; a collected post-run workspace must not be mistaken for a pristine starting state.

## Open the report

Download `experiment-review.zip` from the release, extract it, and open `index.html`. That package includes the current edited media. The repository's `report/index.html` uses release video URLs and local images; opening it from a clone requires an internet connection for video. GitHub's source browser does not execute HTML.

The report is preliminary authored analysis. Raw records and derived visualizations are kept separately. Processing scripts in `processing/` preserve the original local workflow and paths; they are reference code, not a claim of a one-command portable rebuild.

No license grant is inferred for this archival publication. No credentials, private SSH keys, provider auth stores, or browser profiles are intended to be included.
'''
(R/'README.md').write_text(readme,encoding='utf8')
(R/'.gitignore').write_text('__pycache__/\n*.pyc\n.env\n*.key\n*.pem\n.DS_Store\n',encoding='utf8')
(R/'STARTING_STATE.md').write_text('''# Starting state

The physical layout is **arm-003, arm-004, arm-009, arm-008**, left to right. Each arm had its own agent and shared groupchat. Exact prompt/model/effort/access settings are recorded per run; do not assume all six configurations were identical.

Run 1 includes an operator swap of cubes 4 and 1 a few minutes after launch. Its report starting figure uses the post-swap configuration. The original pre-swap records remain preserved.

Runs 2–6 have launch inventories containing 56 files for arm-003 and 55 for each other arm. Every one of those file hashes was matched to archived bytes. Run 1 has preflight evidence and partial hash recovery, but no complete pristine launch filesystem inventory was found. Missing hashes are listed, rather than replaced with guessed files. A station's legacy task/model fields in preflight are not the Pens agent prompt/model; use the run configuration for those.

| Run | Arm 003 | Arm 004 | Arm 009 | Arm 008 |
| --- | --- | --- | --- | --- |
'''+''.join('| '+str(i)+' | '+' | '.join(f'[{a}](runs/run-{i:02}/agents/{a}/starting-state/)' for a in arms)+' |\n' for i in range(1,7)),encoding='utf8')
(R/'runs/README.md').write_text('# Runs\n\n'+''.join(f'- [Run {i:02}](run-{i:02}/README.md) · [groupchat](run-{i:02}/groupchat.txt)\n' for i in range(1,7)),encoding='utf8')
for row in index:
 i=row['run'];p=R/'runs'/f'run-{i:02}'
 (p/'README.md').write_text(f'# Run {i:02}\n\nRun ID: `{row["run_id"]}`\n\n[Groupchat text](groupchat.txt) · [Groupchat JSONL](groupchat.jsonl) · [Configuration](configuration.json) · [Run record](run.json) · [Full data downloads](../../MEDIA.md)\n\n'+f'{row["groupchat_messages"]} groupchat posts; {row["events"]} saved run events.\n\n| Agent | Starting state | Saved reasoning records | Provider events | Tool events | All agent events |\n| --- | --- | ---: | --- | --- | --- |\n'+''.join(f'| {a} | [Files and preflight](agents/{a}/starting-state/) | [{row["saved_reasoning_counts"][a]}](agents/{a}/reasoning.txt) | [JSONL](agents/{a}/provider-events.jsonl) | [JSONL](agents/{a}/tool-events.jsonl) | [JSONL](agents/{a}/events.jsonl) |\n' for a in arms)+'\nRecorded times retain their original timezone offsets. Collected workspaces and media are in release archives; they are not necessarily continuous recordings.\n',encoding='utf8')
(R/'PROVENANCE.md').write_text('''# Provenance and limitations

Original local archives are retained unchanged. Public archives are assembled from those archives, local launch/operational records, and read-only retrieval of saved run 4/6 files from the archive server and stations. No robot movement or new experiment was initiated for this publication.

`provenance/source-inventory.json` lists original packages and their hashes. Release inventories list paths, sizes, and SHA-256 values of published files. `provenance/publication-audit.json` records credential screening and omissions. Original embedded archive manifests describe their original packages; newly added files and redactions are covered by the public release inventories.

Reasoning files contain saved provider `reasoning` records, usually short summaries with empty content arrays. They are not a reconstruction of unrecorded private internal reasoning. Provider events are retained so this can be checked. No synthetic reasoning was added.

Camera data consists of saved episodes and observations, not guaranteed continuous coverage. Composite videos hold the last available frame between observations. The reading-paced exploration edits pause the experiment timeline for message reading. These are derived presentations, not original real-time recordings. Source timestamps and frame indexes should be used for timing analyses.

Run 1's initial configuration was manually changed after launch. Run 2 was stopped incomplete. Run 3 ended with a parking fault on arm-008. Run 5 agreed on moving cubes in numeric temporal sequence rather than sorting their spatial row. Run 6 used the revised sorting prompt. Consult configurations and operational records for other differences (including runtime fixes and duration changes); these are not six identical controlled replicates.

All six principal runs use shared groupchat. Extra preliminary, failed-launch and interrupted-verification records are preserved separately in `data/original-chat-exports` and, where present, raw archives; they are not counted as extra principal runs.

Starting-state recovery uses exact original SHA-256 matches only. The full launch inventory is available for runs 2–6; run 1 recovery is partial. Later workspace snapshots are labeled as collected workspaces, never silently substituted for launch state.

Paths and timestamps inside historical records are preserved for provenance. Credentials and runtime capability configurations are excluded; no provider authentication stores or unrelated user files are included. The repository is a curated public export, not a whole-machine backup.
''',encoding='utf8')

# Surgical report edits preserve all authored results, figures, and current source ordering.
page=REPORT/'index.html';src=page.read_text(encoding='utf8');backup=S/'report-before-repository-links.html'
if not backup.exists():backup.write_text(src,encoding='utf8')
start='<h1>Starting state</h1>'
if 'class="experiment-repository"' not in src:
 assert src.count(start)==1
 src=src.replace(start,start+f'<p class="experiment-repository"><a href="{URL}" target="_blank" rel="noopener">Experiment repository · starting states and raw records</a></p>',1)
matches=list(re.finditer(r'<details[^>]*>\s*<summary>Show a message from this run</summary>.*?</details>',src,re.S))
assert len(matches) in [0,5]
for i,m in reversed(list(enumerate(matches,1))):
 src=src[:m.start()]+f'<p><a href="{URL}/blob/main/runs/run-{i:02}/groupchat.txt" target="_blank" rel="noopener">Read the full Run {i} groupchat</a></p>'+src[m.end():]
# Preserve the requested title even if an older report generator reset the document title.
src=re.sub(r'<title>.*?</title>','<title>Multiagent Cube Sorting</title>',src,count=1)
if 'preliminary benchmarks for AI embodiment with a focus on coordination' not in src:
 src=src.replace('<main>','<main><header class="page-heading"><h1>Multiagent Cube Sorting</h1><p>preliminary benchmarks for AI embodiment with a focus on coordination</p></header>',1)
page.write_text(src,encoding='utf8')
public=src
for name in re.findall(r'<source[^>]+src="assets/([^"]+\.mp4)"',src):public=public.replace('src="assets/'+name+'"','src="'+RELEASE+name+'"')
(R/'report/index.html').write_text(public,encoding='utf8')
# Keep generator links consistent so a later rebuild cannot revive obsolete message expanders.
builder=REPORT/'review/build_page.py';s=builder.read_text(encoding='utf8')
if 'Show a message from this run' in s:
 cp(builder,S/'build_page-before-repository-links.py')
 s=s.replace('<details><summary>Show a message from this run</summary>{msg(*q)}</details>',f'<p><a href="{URL}/blob/main/runs/run-{{int(r):02}}/groupchat.txt" target="_blank" rel="noopener">Read the full Run {{r}} groupchat</a></p>')
 # START is a literal HTML fragment followed by concatenated strings.
 s=s.replace('<h1>Starting state</h1>',start+f'<p class="experiment-repository"><a href="{URL}" target="_blank" rel="noopener">Experiment repository · starting states and raw records</a></p>')
 compile(s,str(builder),'exec');builder.write_text(s,encoding='utf8')
cp(builder,R/'analysis/build_page.py')
print('Documentation and report links updated',flush=True)
