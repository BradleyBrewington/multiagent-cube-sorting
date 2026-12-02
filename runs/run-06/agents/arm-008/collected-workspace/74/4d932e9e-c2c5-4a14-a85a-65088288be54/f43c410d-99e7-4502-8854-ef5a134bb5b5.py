import robot_resources as r,recording,numpy as np
print(recording.start_recording('Cube2 small retention test lift'))
with r.hardware() as b:
 s=r.state(b);T=r.tool_pose(s['joints']);target=T[:3,3]+T[:3,:3]@np.array([0,-.027,0])+[0,0,.035];p=r.cartesian_plan(target,s['joints'],s['limits'],axis=T[:3,2],roll=-20,offset=[0,-.027,0]);print(r.move(b,p['joints'],3,precision=True));print(r.state(b)['tip_xyz_m'])
print(recording.stop_recording(success=False,notes='35mm lift performed; awaiting camera verification of cube retention.'))