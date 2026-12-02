import robot_resources as r,recording
recording.start_recording('Lower cube4 at final rightmost site')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.263,-.008,.04],s['joints'],s['limits'],tilt=35,roll=3,offset=[0,-.025,0]);print(r.move(b,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Lowered at final site; release pending')