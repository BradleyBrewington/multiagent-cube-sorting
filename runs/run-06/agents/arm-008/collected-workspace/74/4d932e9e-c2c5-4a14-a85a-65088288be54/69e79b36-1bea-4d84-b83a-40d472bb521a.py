import robot_resources as r,recording
print(recording.start_recording('Reposition empty pusher outside cube2 right face'))
with r.hardware() as b:
 for xyz in [[.26,-.195,.10],[.24,-.12,.10],[.24,-.12,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=55,roll=0);o=r.move(b,p['joints'],4,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
print(recording.stop_recording(success=False,notes='Empty tip repositioned for left-only slide after backward progress.'))