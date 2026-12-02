import robot_resources as r,recording,numpy as np
recording.start_recording('Cube4 visually checked shorter70deg approach')
with r.hardware() as bus:
 s=r.state(bus);T=r.tool_pose(s['joints']);p=T[:3,3].copy();p[:2]*=.985;p[2]-=.035;a=T[:3,2].copy();a[:2]=a[:2]/np.linalg.norm(a[:2])*np.sin(np.deg2rad(70));a[2]=-np.cos(np.deg2rad(70));ik=r.solve(p,a,s['joints'],s['limits'],roll=0);assert ik['usable_kinematically'];m=r.move(bus,ik['joints'],4,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Approach only, no closure')