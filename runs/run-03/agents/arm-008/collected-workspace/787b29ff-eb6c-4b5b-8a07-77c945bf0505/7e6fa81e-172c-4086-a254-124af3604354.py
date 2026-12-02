import robot_resources as r,recording
recording.start_recording('Cube4 final side descent')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.175,-.176,.035],s['joints'],s['limits'],tilt=35,roll=3,offset=[0,-.025,0]);print(r.move(b,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Side descent before closure')