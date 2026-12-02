import robot_resources as r,recording
recording.start_recording('Park arm004 after completed cube4 relay')
with r.hardware() as bus:
 print(r.move(bus,{'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':39.43},seconds=12,precision=True))
 print(r.move(bus,{'shoulder_pan':13.05,'gripper':50},seconds=10,precision=True))
print(recording.stop_recording(success=True,notes='Arm004 parked empty after cube4 handoff'))