import robot_resources as r,recording
recording.start_recording('Cube2 final20mm backward slide then retract front pusher')
with r.hardware() as b:
 for xyz in [[.27,.15,.025],[.31,.15,.025],[.29,.15,.14]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=60,roll=0);print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Cube2 in inner zone; fresh projection next')