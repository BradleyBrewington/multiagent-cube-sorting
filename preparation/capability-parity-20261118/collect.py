import os,sys,json,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
OUT=Path(__file__).parent
def collect(arm):
    try:
        r=remote(arm,(OUT/'inspect_pi.py').read_text(),timeout=150,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
        (OUT/(arm+'.json')).write_text(json.dumps(r,indent=2))
        return {'arm':arm,'workspace':r['workspace'],'files':len(r['workspace_files']),'health':r['camera_health']}
    except Exception as e:return {'arm':arm,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(collect,['arm-003','arm-004','arm-008','arm-009']):print(json.dumps(r),flush=True)
