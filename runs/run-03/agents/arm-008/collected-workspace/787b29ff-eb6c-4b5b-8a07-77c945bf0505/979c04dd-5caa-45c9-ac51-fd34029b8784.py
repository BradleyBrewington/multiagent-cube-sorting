import robot_resources as r,recording
recording.start_recording('Cube1 visually aligned descent')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.25,-.012,.065],s['joints'],s['limits'],tilt=30,roll=22,offset=[0,-.025,0]);print(r.move(b,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Approach only; cube not yet grasped')