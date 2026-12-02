import robot_resources as r, recording
print(recording.start_recording('Observed closed-pusher tabletop slide of cube2 leftward'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.205,-.175,.025],s['joints'],s['limits'],tilt=30,roll=0)
 print(r.move(b,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='Partial relay slide; observe before next step'))