import robot_resources as r,recording
recording.start_recording('Lift empty jaws clear after observed cube2 contact')
with r.hardware() as bus:
 s=r.state(bus);T=r.tool_pose(s['joints']);p=T[:3,3].copy();p[2]+=.04;ik=r.solve(p,T[:3,2],s['joints'],s['limits'],roll=0);assert ik['usable_kinematically'];m=r.move(bus,ik['joints'],3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(True,'Empty retreat segment; no grasp claimed')