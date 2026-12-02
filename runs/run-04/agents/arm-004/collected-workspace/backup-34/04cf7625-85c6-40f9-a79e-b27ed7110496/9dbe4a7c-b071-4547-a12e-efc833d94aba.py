import robot_resources as r,recording,numpy as np
recording.start_recording('Approach now-upright cube3 aligned to diagonal faces')
o=np.array([-.229174399,.973385378,0])*.025
with r.hardware() as bus:
 print(r.move(bus,{'gripper':60},2))
 for xyz in [[.252,-.236,.10],[.252,-.236,.055]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=16.25,offset=o);a=r.move(bus,p['joints'],7,precision=True);print(a)
  if any(abs(a['requested'][j]-a['final'][j])>2 for j in a['requested']):raise RuntimeError('Tracking')
recording.stop_recording(success=False,notes='Pregrasp inspection')