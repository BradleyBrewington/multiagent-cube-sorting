import robot_resources as r,json,recording
recording.start_recording('Reduce loaded extension using tilt40 before cube2 set-down')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.226,-.232,.10],s['joints'],s['limits'],tilt=40,roll=-13,offset=[0,-.0225,0]);m=r.move(bus,p['joints'],3,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Recovery only; placement pending')