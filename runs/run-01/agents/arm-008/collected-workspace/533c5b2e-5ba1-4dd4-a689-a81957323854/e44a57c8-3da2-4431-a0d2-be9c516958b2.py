import robot_resources as r,recording,json
print(recording.start_recording('Elevated empty-gripper camera survey of station neighbors; no grasp'))
with r.hardware() as bus:
 print(json.dumps(r.move(bus,{'shoulder_pan':40},4,precision=True)))