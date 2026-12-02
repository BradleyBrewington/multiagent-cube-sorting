import robot_resources as r,recording
recording.start_recording('Cube4 retention lift')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.175,-.176,.12],s['joints'],s['limits'],tilt=35,roll=3,offset=[0,-.025,0]);print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='High lift pending visual evidence')