import recording,calibrate_workspace as c
from lerobot.motors import Motor,MotorNormMode
from lerobot.motors.feetech import FeetechMotorsBus
recording.start_recording('Single overload relief through documented fault-tolerant register interface')
b=FeetechMotorsBus(port=recording.serial_port(),motors={'gripper':Motor(6,'sts3215',MotorNormMode.RANGE_0_100)})
try:
 b.connect(handshake=False)
 recording.arm_writer_lease()
 assert c.fault_bits(b,'gripper')==c.OVERLOAD
 temp,_=c.read_register(b,'Present_Temperature','gripper');print('temperature',temp);assert temp<60
 pos,_=c.read_register(b,'Present_Position','gripper')
 c.write_register(b,'Goal_Position','gripper',pos)
 print('cleared',c.recover_overload(b,'gripper'));print('fault',c.fault_bits(b,'gripper'))
finally:
 b.disconnect(disable_torque=False)
recording.stop_recording(success=True,notes='Goal relieved to measured position; single overload reset, cube supported on tabletop')