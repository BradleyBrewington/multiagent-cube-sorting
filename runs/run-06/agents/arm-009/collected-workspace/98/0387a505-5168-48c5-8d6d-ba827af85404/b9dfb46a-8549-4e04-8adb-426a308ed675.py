import robot_resources as r,recording
recording.start_recording('Carry cube2 across clear center workspace')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.18,-.15,.14],s['joints'],s['limits'],tilt=35,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],12,precision=True))
recording.stop_recording(success=False,notes='Inspect retained transport before seam')