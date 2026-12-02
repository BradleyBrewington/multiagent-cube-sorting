import recording,calibrate_workspace as c
from lerobot.motors import Motor,MotorNormMode
from lerobot.motors.feetech import FeetechMotorsBus
b=FeetechMotorsBus(port=recording.serial_port(),motors={'shoulder_pan':Motor(1,'sts3215',MotorNormMode.DEGREES)})
try:
 b.connect(handshake=False)
 for name in ['Present_Position','Goal_Position','Present_Temperature','Present_Load','Present_Voltage','Status','Torque_Enable','Min_Position_Limit','Max_Position_Limit']:
  print(name,c.read_register(b,name,'shoulder_pan'))
finally:b.disconnect(disable_torque=False)
