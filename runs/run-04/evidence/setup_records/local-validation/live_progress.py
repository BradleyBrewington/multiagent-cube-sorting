import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import gateway
rid=json.loads((OUT/'run.json').read_text())['run_id']
code='''import json,subprocess,time
from pathlib import Path
root=Path('/var/lib/armfarm-server/pens')/RID
def cmd(args):
 try:
  p=subprocess.run(args,capture_output=True,text=True,timeout=6);return {'code':p.returncode,'output':p.stdout[-5000:]}
 except subprocess.TimeoutExpired:return {'timeout':True}
files=[{'path':str(p.relative_to(root)),'bytes':p.stat().st_size,'modified':p.stat().st_mtime} for p in root.rglob('*') if p.is_file() and p.name!='mcp.json' and (p.suffix in ('.jsonl','.stderr','.log') or len(p.relative_to(root).parts)<2)]
out={'time':time.time(),'files':files,'services':cmd(['systemctl','is-active','armfarm-pen-worker','postgresql@17-main','armfarm-pens']),'memory':cmd(['free','-m']),'load':Path('/proc/loadavg').read_text(),'processes':cmd(['ps','-eo','comm,stat,wchan:24','--sort=comm'])}
print(json.dumps(out))
'''.replace('RID',repr(rid))
d=gateway(code,timeout=45);(OUT/'live-progress.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
