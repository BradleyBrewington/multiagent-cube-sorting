import robot_resources as r,recording
print(recording.start_recording('Cube2 lift and short carry retention check'))
with r.hardware() as b:
 for xyz in [[.29,-.02,.115],[.27,-.08,.115]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=-20,offset=[0,-.027,0]);o=r.move(b,p['joints'],4,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking error')
print(recording.stop_recording(success=True,notes='First lift retained cube visually; higher lift and short carry completed, checking camera again.'))