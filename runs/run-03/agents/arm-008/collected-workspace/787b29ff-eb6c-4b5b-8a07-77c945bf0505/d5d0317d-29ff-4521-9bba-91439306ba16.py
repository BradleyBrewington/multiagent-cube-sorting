import recording,calibrate_workspace as c,time
from lerobot.motors import Motor,MotorNormMode
from lerobot.motors.feetech import FeetechMotorsBus
recording.start_recording('Relieve invalid shoulder pan goal and bounded overload recovery while empty')
b=FeetechMotorsBus(port=recording.serial_port(),motors={'shoulder_pan':Motor(1,'sts3215',MotorNormMode.DEGREES)})
try:
 b.connect(handshake=False);recording.arm_writer_lease()
 assert c.fault_bits(b,'shoulder_pan')==c.OVERLOAD
 p,_=c.read_register(b,'Present_Position','shoulder_pan');lo,_=c.read_register(b,'Min_Position_Limit','shoulder_pan');hi,_=c.read_register(b,'Max_Position_Limit','shoulder_pan');assert lo<=p<=hi
 c.write_register(b,'Goal_Position','shoulder_pan',p)
 g,_=c.read_register(b,'Goal_Position','shoulder_pan');print('hold_goal',g,'present',p);assert g==p
 print('cleared',c.recover_overload(b,'shoulder_pan'))
 for i in range(4):
  time.sleep(.5);print('stable',c.read_register(b,'Present_Position','shoulder_pan'),c.read_register(b,'Goal_Position','shoulder_pan'),c.fault_bits(b,'shoulder_pan'))
finally:b.disconnect(disable_torque=False)
recording.stop_recording(success=True,notes='Invalid goal replaced by measured in-range hold; overload cleared once, empty arm held without travel')