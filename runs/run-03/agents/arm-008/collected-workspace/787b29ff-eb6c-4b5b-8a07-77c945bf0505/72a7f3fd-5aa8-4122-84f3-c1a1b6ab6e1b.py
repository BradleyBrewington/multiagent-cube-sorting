import robot_resources as r,recording
recording.start_recording('Lower cube1 at left handoff')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.17,-.28,.045],s['joints'],s['limits'],tilt=40,roll=22,offset=[0,-.025,0]);print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Lowered; release pending camera check')