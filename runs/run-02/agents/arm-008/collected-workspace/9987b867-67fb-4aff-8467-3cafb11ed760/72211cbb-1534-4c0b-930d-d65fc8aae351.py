import robot_resources as r,json,recording
recording.start_recording('Cube2 improved handoff approach to previous release pose at90mm')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.246,-.182,.09],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0]);print('minz',p['minimum_interpolated_tip_z_m']);m=r.move(bus,p['joints'],6,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Approach only; grasp pending')