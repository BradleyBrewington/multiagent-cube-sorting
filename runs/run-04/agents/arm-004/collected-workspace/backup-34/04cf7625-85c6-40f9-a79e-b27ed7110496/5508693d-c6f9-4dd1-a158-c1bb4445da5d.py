import robot_resources as r,recording,numpy as np
recording.start_recording('Reorient jaws to cube3 side faces')
o=np.array([-.229174399,.973385378,0])*.025
with r.hardware() as bus:
 for xyz in [[.287,-.229,.11],[.287,-.229,.045]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=40,roll=65,offset=o);a=r.move(bus,p['joints'],6,precision=True);print(a)
  if any(abs(a['requested'][j]-a['final'][j])>2 for j in a['requested']):raise RuntimeError('Tracking')
recording.stop_recording(success=False,notes='Reoriented pregrasp inspection')