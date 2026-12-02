import robot_resources as r,recording
recording.start_recording('Cube2 elevated outward fixed-jaw clearance correction')
with r.hardware() as bus:
 s=r.state(bus);T=r.tool_pose(s['joints']);p=T[:3,3].copy();p+=T[:3,1]*.020;ik=r.solve(p,T[:3,2],s['joints'],s['limits'],roll=0);assert ik['usable_kinematically'];m=r.move(bus,ik['joints'],3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Alignment only no grasp')