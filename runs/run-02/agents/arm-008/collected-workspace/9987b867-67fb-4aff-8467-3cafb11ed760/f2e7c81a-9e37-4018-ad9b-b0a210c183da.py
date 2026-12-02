import robot_resources as r,json,recording
recording.start_recording('Controlled cube2 set-down20mm lower after bounded loaded residual')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.226,-.232,.045],s['joints'],s['limits'],tilt=40,roll=-13,offset=[0,-.0225,0]);m=r.move(bus,p['joints'],3.5,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Placement pending current images')