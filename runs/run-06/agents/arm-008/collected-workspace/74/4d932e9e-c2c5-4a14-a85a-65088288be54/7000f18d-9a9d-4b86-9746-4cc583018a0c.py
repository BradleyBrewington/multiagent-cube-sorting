import robot_resources as r,recording,numpy as np
print(recording.start_recording('Cube2 modified reachable retraction and opposite radial approach'))
with r.hardware() as b:
 s=r.state(b);T=r.tool_pose(s['joints']);p=r.cartesian_plan(T[:3,3]+[0,0,.055],s['joints'],s['limits'],axis=T[:3,2],roll=90);print(r.move(b,p['joints'],4,precision=True))
 s=r.state(b);p=r.cartesian_plan([.27,-.12,.14],s['joints'],s['limits'],tilt=40,roll=90);print(r.move(b,p['joints'],4,precision=True))
 print(r.move(b,{'gripper':45},2))
 for xyz,tilt in [([.29,-.14,.14],50),([.32,-.162,.07],40),([.32,-.162,.025],30)]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=-90,offset=[0,-.03,0]);o=r.move(b,p['joints'],5,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
print(recording.stop_recording(success=False,notes='Opposite radial jaw pregrasp, visual check required before closure.'))