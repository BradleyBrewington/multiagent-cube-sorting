import robot_resources as r, recording
recording.start_recording(task='Release cube4 at right relay and park')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},seconds=2))
 s=r.state(bus);p=r.cartesian_plan([.18,.23,.14],s['joints'],s['limits'],tilt=30,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=3,precision=True))
 print(r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':-20,'gripper':50},seconds=5,precision=True))
print(recording.stop_recording(success=True,notes='Cube4 placed at right relay; park complete. Overall sorting not yet complete.'))