import robot_resources as r, recording
print(recording.start_recording('Revised reachable tilt30 approach outside right face of cube2'))
with r.hardware() as b:
 for xyz in [[.18,-.055,.12],[.18,-.055,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0)
  o=r.move(b,p['joints'],5,precision=True);print(o)
  if max(abs(o['requested'][k]-o['final'][k]) for k in o['requested'])>4:raise RuntimeError('tracking')
print(recording.stop_recording(success=False,notes='Pusher positioned; inspect before slide'))