import robot_resources as r,recording,numpy as np
print(recording.start_recording('Cube2 recovery change grasp orientation to avoid wrist-camera interference'))
with r.hardware() as b:
 s=r.state(b);T=r.tool_pose(s['joints']);p=r.cartesian_plan(T[:3,3]+[0,0,.10],s['joints'],s['limits'],axis=T[:3,2],roll=25);print(r.move(b,p['joints'],4,precision=True))
 for xyz,tilt in [([.32,-.155,.10],30),([.32,-.155,.045],20)]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=90,offset=[0,-.03,0]);o=r.move(b,p['joints'],5,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
print(recording.stop_recording(success=False,notes='New radial jaw orientation approached cube; awaiting visual verification.'))