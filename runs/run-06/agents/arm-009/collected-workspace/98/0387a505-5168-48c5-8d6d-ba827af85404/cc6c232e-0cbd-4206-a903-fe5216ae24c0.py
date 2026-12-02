import robot_resources as r,recording
recording.start_recording('Cube2 vertical descent to full sidewall grasp')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.223,.160,.030],s['joints'],s['limits'],tilt=0,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Observe before closing')