import robot_resources as r,json,recording
recording.start_recording('Cube2 placement descent at retracted left staging to55mm')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.246,-.182,.055],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0]);m=r.move(bus,p['joints'],3.5,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Placement descent ongoing')