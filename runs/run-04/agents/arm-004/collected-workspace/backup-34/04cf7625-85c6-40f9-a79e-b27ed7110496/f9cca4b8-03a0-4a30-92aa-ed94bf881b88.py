import robot_resources as r,recording
recording.start_recording('Clear unsuccessful cube3 grasp')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':65},2))
 s=r.state(bus);p=r.cartesian_plan([.29,-.23,.12],s['joints'],s['limits'],tilt=45,roll=16.25,offset=[-.00573,.02433,0]);print(r.move(bus,p['joints'],6,precision=True))
recording.stop_recording(success=True,notes='Tool cleared; cube on table')