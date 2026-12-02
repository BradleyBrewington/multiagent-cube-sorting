import robot_resources as r,recording
print(recording.start_recording('Reposition pusher around right face to eliminate forward drift'))
with r.hardware() as b:
 for xyz in [[.225,-.19,.07],[.25,-.175,.07],[.25,-.175,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=55,roll=0);o=r.move(b,p['joints'],4,precision=True);print(o)
  if max(abs(o['requested'][k]-o['final'][k]) for k in o['requested'])>4: raise RuntimeError('tracking')
print(recording.stop_recording(success=False,notes='Repositioned for right side contact; inspect'))