import robot_resources as r,recording
print(recording.start_recording('Reposition outside cube2 right face after observed contact loss'))
with r.hardware() as b:
 for xyz in [[.25,-.295,.06],[.275,-.305,.06],[.275,-.305,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=65,roll=0);o=r.move(b,p['joints'],4,precision=True);print(o)
  if max(abs(o['requested'][k]-o['final'][k]) for k in o['requested'])>4:raise RuntimeError('tracking')
print(recording.stop_recording(success=False,notes='Final relay pusher alignment; inspect'))