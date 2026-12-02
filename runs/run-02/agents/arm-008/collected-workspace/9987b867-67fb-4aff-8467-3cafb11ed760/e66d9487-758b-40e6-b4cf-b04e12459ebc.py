import robot_resources as r,json,recording
recording.start_recording('Cube2 retained grasp test to85mm midpoint')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.2654,-.0126,.085],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0]);m=r.move(bus,p['joints'],3,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Lifting; final retained grasp verdict pending images')