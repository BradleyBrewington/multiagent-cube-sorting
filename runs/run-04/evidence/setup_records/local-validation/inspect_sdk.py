import json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
script='''import inspect,json
from lerobot.motors.feetech import FeetechMotorsBus
from lerobot.motors import Motor,MotorNormMode
b=FeetechMotorsBus(port='/dev/null',motors={'shoulder_pan':Motor(1,'sts3215',MotorNormMode.DEGREES)})
objects={'packet_read_rx':b.packet_handler.readRx,'packet_type':type(b.packet_handler),'bus_sync_read':b._sync_read,'bus_read':b._read,'sync_txrx':b.sync_reader.txRxPacket,'sync_rx':b.sync_reader.rxPacket,'packet_read':b.packet_handler.readTxRx,'packet_rx':b.packet_handler.rxPacket}
print(json.dumps({k:{'path':inspect.getfile(v),'source':inspect.getsource(v)} for k,v in objects.items()}))
'''
code='import subprocess,json\np=subprocess.run(["/opt/armfarm/venv/bin/python","-c",'+repr(script)+'],capture_output=True,text=True);assert p.returncode==0,p.stderr;print(p.stdout)'
d=remote('arm-008',code,timeout=45,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/'sdk-source.json').write_text(json.dumps(d,indent=2));print(d['packet_read_rx']['source']);print(d['packet_type']['source'][:700])
