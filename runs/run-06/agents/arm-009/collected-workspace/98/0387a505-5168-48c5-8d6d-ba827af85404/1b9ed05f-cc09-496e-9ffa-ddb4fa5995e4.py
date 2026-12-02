import robot_resources as r,recording
recording.start_recording('Ten millimetre inward cube2 push')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.20,.38,.025],s['joints'],s['limits'],tilt=70,roll=0);print(r.move(b,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='10mm inward step, inspect')