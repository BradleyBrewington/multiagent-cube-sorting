import robot_resources as r,recording
recording.start_recording('Cube2 retention test lift80mm')
with r.hardware() as bus:
 s=r.state(bus);T=r.tool_pose(s['joints']);p=T[:3,3].copy();p[2]+=.08;ik=r.solve(p,T[:3,2],s['joints'],s['limits'],roll=0);assert ik['usable_kinematically'];m=r.move(bus,ik['joints'],5,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Lift completed, retention awaits camera verification')