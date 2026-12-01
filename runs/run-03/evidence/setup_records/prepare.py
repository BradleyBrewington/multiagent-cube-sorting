import concurrent.futures,json,os,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
def check(arm):
 code='''import json,sys
from pathlib import Path
sys.path.insert(0,'/opt/armfarm');from runner.reset_agent import baseline,preserved
root=Path('/var/lib/armfarm/stations/armfarm');c=json.loads((root/'settings.json').read_text());b=baseline();expected={**b['files'],**preserved(root/'settings.json',c)}
print(json.dumps({'arm':c['designation'],'expected':expected,'baseline_sha256':b['sha256']}))'''
 d=remote(arm,code,timeout=45,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(arm+'-inventory.json')).write_text(json.dumps(d,indent=2));return arm,len(d['expected'])
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for x in pool.map(check,['arm-003','arm-004','arm-008','arm-009']):print(x)
source=ROOT/'validation/repeat-sorting-20261119'
s=(source/'launch.py').read_text().replace('67267e7b-8dea','67267e7b-8dea')
s=s.replace('67267e7b-8de7-49ee-b66e-2df28ec0558c','6f0725c6-61ed-43bd-8559-c5729cc4b1a5').replace('repeat 2','repeat 3').replace('repetition=2','repetition=3').replace('original starting files','updated supplied baseline').replace('identical_to_original_start','identical_to_updated_baseline').replace('user selected current cube arrangement','user reshuffled cubes; updated factual tool contracts and numeric motion feedback')
(OUT/'launch.py').write_text(s)
shutil.copy2(source/'status.py',OUT/'status.py')
(OUT/'starting-arrangement.json').write_text(json.dumps({'left_to_right':[4,2,3,1],'arms_left_to_right':['arm-003','arm-004','arm-009','arm-008'],'source':'operator-requested shuffle, observed in prelaunch camera images','previous_run_id':'6f0725c6-61ed-43bd-8559-c5729cc4b1a5','tool_interface_change_record':'C:/dev/ArmFarm_init/validation/tool-contracts-20261119/verification.json'},indent=2))
