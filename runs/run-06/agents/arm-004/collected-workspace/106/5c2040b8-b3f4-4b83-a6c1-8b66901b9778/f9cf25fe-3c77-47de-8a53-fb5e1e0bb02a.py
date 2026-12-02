import robot_resources as r, recording,json
print(recording.start_recording('Return empty arm to parking'))
with r.hardware() as b:
 for a in [-60,-20,13.05]:print(r.move(b,{'shoulder_pan':a},seconds=2,precision=True))
 print(r.move(b,dict(json.load(open('capabilities.json'))['parking_joints_deg'],gripper=50),seconds=1,precision=True))
print(recording.stop_recording(success=True,notes='Parked after visual station survey'))