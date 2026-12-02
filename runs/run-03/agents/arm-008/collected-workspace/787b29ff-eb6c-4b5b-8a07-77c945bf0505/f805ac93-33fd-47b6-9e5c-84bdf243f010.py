import robot_resources as r,recording
recording.start_recording('Release cube4 at final rightmost location')
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 s=r.state(b);p=r.cartesian_plan([.263,-.008,.14],s['joints'],s['limits'],tilt=35,roll=3,offset=[0,-.025,0]);print(r.move(b,p['joints'],6,precision=True))
recording.stop_recording(success=True,notes='Cube4 released at final rightmost site, empty gripper retracted')