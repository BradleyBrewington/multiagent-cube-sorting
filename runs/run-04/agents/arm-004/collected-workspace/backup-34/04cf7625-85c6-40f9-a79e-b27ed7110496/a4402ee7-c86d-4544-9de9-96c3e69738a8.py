import robot_resources as r,recording,numpy as np
recording.start_recording('Continue cube2 approach from observed clear elevated pose')
o=np.array([-.229174399,.973385378,0])*.032
with r.hardware() as bus:
 for xyz in [[.12,.28,.12],[.081,.361,.10],[.081,.361,.06]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=40,roll=0,offset=o);a=r.move(bus,p['joints'],7,precision=True);print(a)
  if any(abs(a['requested'][j]-a['final'][j])>3 for j in a['requested']):raise RuntimeError('Tracking')
recording.stop_recording(success=False,notes='Pregrasp inspection')