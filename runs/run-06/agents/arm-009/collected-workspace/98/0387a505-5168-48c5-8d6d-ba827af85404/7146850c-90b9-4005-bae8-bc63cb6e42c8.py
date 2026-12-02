import robot_resources as r,recording
recording.start_recording('Continue cube2 short backward slide')
with r.hardware() as b:
 for xyz in [[.24,.335,.025],[.22,.335,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=70,roll=0);print(r.move(b,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Two20mm backward segments')