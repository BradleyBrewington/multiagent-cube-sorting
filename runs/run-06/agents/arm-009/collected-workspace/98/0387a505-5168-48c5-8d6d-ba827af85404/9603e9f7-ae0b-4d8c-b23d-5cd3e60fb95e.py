import robot_resources as r,recording,numpy as np
recording.start_recording('Grip and short test-lift cube2')
with r.hardware() as b:
 print(r.grip(b))
 s=r.state(b);T=np.array(s['tip_transform']);xyz=T[:3,3]+T[:3,:3]@np.array([0,-.027,0]);xyz[2]+=.035
 p=r.cartesian_plan(xyz,s['joints'],s['limits'],axis=s['tip_axis_base'],roll=s['joints']['wrist_roll'],offset=[0,-.027,0]); print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Test lift awaiting visual retention')