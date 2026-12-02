import robot_resources as r,recording
recording.start_recording('Release cube1 left handoff and retract')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':55},2))
 s=r.state(bus);p=r.cartesian_plan([.14,-.37,.12],s['joints'],s['limits'],tilt=55,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=True,notes='Cube1 released to left handoff; camera verification pending')