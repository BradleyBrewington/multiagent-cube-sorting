import json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
code='''import json,sys,subprocess
from pathlib import Path
root=Path('/var/lib/armfarm/stations/armfarm')
script="""import sys,json,inspect
sys.path.insert(0,'/var/lib/armfarm/stations/armfarm/prepared/sorting-20261118/workspace/tools')
import robot_resources as rr
from lerobot.motors.feetech import FeetechMotorsBus
from lerobot.motors.motors_bus import MotorsBus
print(json.dumps({'rr_bus':inspect.getsource(rr.robot) if hasattr(rr,'robot') else '', 'bus_module':inspect.getfile(FeetechMotorsBus),'sync_write':inspect.getsource(MotorsBus.sync_write),'unnormalize':inspect.getsource(MotorsBus._unnormalize),'settings_keys':list(json.load(open('/var/lib/armfarm/stations/armfarm/settings.json')).keys())}))
"""
p=subprocess.run(['/opt/armfarm/venv/bin/python','-c',script],capture_output=True,text=True)
assert p.returncode==0,p.stderr
print(p.stdout)
'''
d=remote('arm-008',code,timeout=45,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/'driver-source.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
