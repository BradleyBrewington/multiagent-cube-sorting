import robot_resources as r,recording
recording.start_recording(task='Release extended cube4 handoff and park')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},seconds=2))
 s=r.state(bus);p=r.cartesian_plan([.16,.30,.13],s['joints'],s['limits'],tilt=40,roll=0,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=3,precision=True))
 print(r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':-20,'gripper':50},seconds=5,precision=True))
print(recording.stop_recording(success=True,notes='Cube1 finalized leftmost; cube4 farther-right handoff placed for004; overall sorting still incomplete'))