import robot_resources as r,recording
recording.start_recording('Align front pusher laterally and short backward push')
with r.hardware() as b:
 for xyz in [[.28,.335,.025],[.26,.335,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=70,roll=0);print(r.move(b,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Short push verification')