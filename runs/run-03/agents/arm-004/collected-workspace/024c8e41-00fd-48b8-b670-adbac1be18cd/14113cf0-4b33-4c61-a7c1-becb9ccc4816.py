import robot_resources as r,recording
recording.start_recording('Withdraw empty gripper after missed cube4 grasp and park')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.190,-.327,.12],s['joints'],s['limits'],tilt=60,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=8,precision=True))
 print(r.move(bus,{'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':39.43},seconds=18,precision=True))
 print(r.move(bus,{'shoulder_pan':13.05,'gripper':50},seconds=9,precision=True))
print(recording.stop_recording(success=False,notes='Cube4 pickup unsuccessful; arm parked empty for peer repositioning'))