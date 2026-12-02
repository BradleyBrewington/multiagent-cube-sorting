import robot_resources as r,recording,json
recording.start_recording('Clear and park after cube2 extended reach alignment attempts')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.16,.32,.15],s['joints'],s['limits'],tilt=60,roll=16.25);print(r.move(bus,p['joints'],7,precision=True));c=json.load(open('capabilities.json'));print(r.move(bus,{**c['parking_joints_deg'],'gripper':50},12,precision=True))
recording.stop_recording(success=True,notes='Arm clear and parked; cube2 stable on table, extended transfer not complete')