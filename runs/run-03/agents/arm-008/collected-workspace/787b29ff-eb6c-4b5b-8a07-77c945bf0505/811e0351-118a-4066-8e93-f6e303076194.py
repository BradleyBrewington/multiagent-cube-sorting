import robot_resources as r,recording
recording.start_recording('Release cube1 to left handoff and retract')
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 s=r.state(b);p=r.cartesian_plan([.17,-.28,.12],s['joints'],s['limits'],tilt=40,roll=22,offset=[0,-.025,0]);print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=True,notes='Released cube1 on tabletop left handoff; retracted empty')