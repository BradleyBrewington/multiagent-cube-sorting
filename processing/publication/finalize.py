from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil,re
S=Path(__file__).parent;R=Path(r'C:\dev\multiagent-cube-sorting');D=Path(r'C:\Users\bmbre\Downloads');URL='https://github.com/BradleyBrewington/multiagent-cube-sorting/releases/download/experiment-data-v1/'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assets=[]
for p in sorted((S/'releases').iterdir()):
 if p.suffix not in ['.zip','.mp4']:continue
 assets.append({'file':p.name,'bytes':p.stat().st_size,'sha256':digest(p),'url':URL+p.name})
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
save(R/'data/release-assets.json',assets)
sha=''.join(a['sha256']+'  '+a['file']+'\n' for a in assets)
(S/'releases/SHA256SUMS.txt').write_text(sha,encoding='utf8');(R/'data/SHA256SUMS.txt').write_text(sha,encoding='utf8')
text='''# Recordings and full archive downloads

Large binary data is stored in the [experiment-data-v1 release](https://github.com/BradleyBrewington/multiagent-cube-sorting/releases/tag/experiment-data-v1), rather than in Git history. All ZIP parts are independently readable ZIP files. Download **every part for a run** and extract them into the same directory; they share a `run-XX/` root. Do not concatenate the parts.

Each run's full archive includes available workspaces, observations, camera episodes, frame indexes, events and setup records. `PUBLIC_FILE_INVENTORY.json` covers the assembled run, so a single part alone will not contain every listed file. Original embedded archive inventories describe the original export; they may not include later supplemental retrievals. Individual camera episodes are intermittent, not continuous full-session coverage.

The report package includes its media for offline viewing. Separate MP4s are the videos embedded in the repository's HTML report. Older local editing drafts were preserved locally and are not duplicated in this release.

| File | Size (decimal GB) | SHA-256 |
| --- | ---: | --- |
'''
for a in assets:text+=f'| [{a["file"]}]({a["url"]}) | {a["bytes"]/1e9:.3f} | `{a["sha256"]}` |\n'
text+='\n[Machine-readable release manifest](data/release-assets.json) · [Checksums](data/SHA256SUMS.txt)\n'
(R/'MEDIA.md').write_text(text,encoding='utf8')
scans={}
for name in ['raw-secret-scan.json','repo-secret-scan.json','remote-secret-scan-final.json','repo-secret-scan-final.json']:
 p=S/name;rows=json.loads(p.read_text());assert len(rows)==0,(name,len(rows));scans[name]={'scanner':'gitleaks 8.30.1','findings':0}
audit={'created_at':datetime.now(timezone.utc).isoformat(),'scope':'Six principal runs; extra saved launch/chat records retained separately','scans':scans,'opaque_token_check_findings':len(json.loads((S/'opaque-secret-candidates.json').read_text())),'exact_starting_files_verified_in_git':1133,'exclusions':['Runtime MCP capability configuration files','Private SSH keys and provider authentication stores','Browser profiles and unrelated local files','Recompilable Python bytecode and lock files from release packages','Incomplete transport streams; recovered complete files were retained and remaining files fetched again'],'media_policy':'Per-run raw archives plus the current edited report and videos. Older derived editing drafts remain preserved locally.','groupchat_messages':835,'saved_reasoning_records':2217,'starting_state_limitation':'Run 1 has partial preflight-hash recovery and no complete pristine launch manifest; runs 2–6 have all launch inventory hashes matched.'}
save(R/'provenance/publication-audit.json',audit)
for p in (R/'runs').glob('run-*/agents/*/collected-workspace/README-publication.md'):
 p.write_text(p.read_text().replace('`../../../MEDIA.md`','[MEDIA.md](../../../../../MEDIA.md)'),encoding='utf8')
# Refresh the user's existing shareable report ZIP with the linked report.
shutil.copy2(S/'releases/experiment-review.zip',D/'ArmFarm-experiment-review.zip')
print(json.dumps({'assets':len(assets),'bytes':sum(a['bytes'] for a in assets),'groupchat_messages':835,'saved_reasoning_records':2217}),flush=True)
