import robot_resources as r,recording,numpy as np
recording.start_recording('Approach cube3 left-front for relay')
o=np.array([-.229174399,.973385378,0])*.030
with r.hardware() as bus:
 for xyz in [[.24,-.12,.14],[.313,-.222,.12]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=50,roll=16.25,offset=o)
  a=r.move(bus,p['joints'],8,precision=True);print(a)
  if any(abs(a['requested'][j]-a['final'][j])>2 for j in a['requested']):raise RuntimeError('Tracking')
 print(r.move(bus,{'gripper':65},2))
recording.stop_recording(success=False,notes='Approach only')