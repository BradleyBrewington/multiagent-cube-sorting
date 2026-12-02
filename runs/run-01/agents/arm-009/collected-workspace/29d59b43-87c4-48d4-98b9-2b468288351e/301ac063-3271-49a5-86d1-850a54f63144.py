import robot_resources as r,recording,numpy as np
recording.start_recording('Cube2 recovery tilted shorter-reach placement')
with r.hardware() as bus:
 s=r.state(bus);T=r.tool_pose(s['joints']);p=T[:3,3].copy();p[0]-=.01;p[1]+=.005;p[2]-=.018;a=T[:3,2].copy();a[:2]=a[:2]/np.linalg.norm(a[:2])*.8660254;a[2]=-.5;ik=r.solve(p,a,s['joints'],s['limits'],roll=0);assert ik['usable_kinematically'];m=r.move(bus,ik['joints'],3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Small recovery descent; support to inspect')