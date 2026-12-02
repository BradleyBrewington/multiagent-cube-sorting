import robot_resources as r,recording
recording.start_recording('Approach cube1 for grasp')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.27,-.003,.040],s['joints'],s['limits'],tilt=30,roll=-25,offset=[0,-.025,0]);print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Approach only; awaiting visual grasp alignment')