import robot_resources as r,recording,json
recording.start_recording('Park after cube3 did not retain on transport')
with r.hardware() as bus:
 c=json.load(open('capabilities.json')); print(r.move(bus,{**c['parking_joints_deg'],'gripper':50},10,precision=True))
recording.stop_recording(success=True,notes='Empty arm parked; cube3 remains left-front on table')