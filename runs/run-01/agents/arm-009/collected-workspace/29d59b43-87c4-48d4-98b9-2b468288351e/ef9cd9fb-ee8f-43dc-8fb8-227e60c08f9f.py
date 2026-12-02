import robot_resources as r,recording
recording.start_recording('Shorten loaded reach20mm for cube2 recovery placement')
with r.hardware() as bus:
 s=r.state(bus);T=r.tool_pose(s['joints']);p=T[:3,3].copy();p[0]-=.02;p[1]+=.01;p[2]-=.015;ik=r.solve(p,T[:3,2],s['joints'],s['limits'],roll=0);assert ik['usable_kinematically'];m=r.move(bus,ik['joints'],3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Recovery placement ongoing; support not yet verified')