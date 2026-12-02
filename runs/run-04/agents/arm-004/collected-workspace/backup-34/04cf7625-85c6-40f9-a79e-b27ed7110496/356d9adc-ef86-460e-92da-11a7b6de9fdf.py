import robot_resources as r,recording,json
recording.start_recording('Clear cube3 after failed side grasp')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':65},2));c=json.load(open('capabilities.json'));print(r.move(bus,{**c['parking_joints_deg'],'gripper':50},10,precision=True))
recording.stop_recording(success=True,notes='Empty arm clear and parked for current cube pose inspection')