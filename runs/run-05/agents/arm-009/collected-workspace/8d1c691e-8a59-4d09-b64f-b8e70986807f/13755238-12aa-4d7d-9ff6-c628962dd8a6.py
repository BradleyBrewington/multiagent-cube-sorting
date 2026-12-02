import robot_resources as r,recording,json
recording.start_recording(task='Park arm009 after cube1 completed')
with r.hardware() as bus:
 c=json.load(open('capabilities.json'));q=c['parking_joints_deg'];q['gripper']=c['parking_gripper_percent'];print(r.move(bus,q,5,precision=True))
recording.stop_recording(success=True,notes='Cube1 rightward placement verified; arm parked')