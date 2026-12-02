import robot_resources as r,recording
recording.start_recording('Cube2 front-face push backward 20mm')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.33,.15,.025],s['joints'],s['limits'],tilt=60,roll=0);print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Increment then inspect')