import robot_resources as r,recording
recording.start_recording('Cube1 final approach')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.25,-.012,.035],s['joints'],s['limits'],tilt=30,roll=22,offset=[0,-.025,0]);print(r.move(b,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Approach only; no grip yet')