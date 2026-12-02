import robot_resources as r,recording
recording.start_recording('Short backward tabletop push cube2')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.28,.31,.025],s['joints'],s['limits'],tilt=70,roll=0);print(r.move(b,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='20mm push, observe cube')