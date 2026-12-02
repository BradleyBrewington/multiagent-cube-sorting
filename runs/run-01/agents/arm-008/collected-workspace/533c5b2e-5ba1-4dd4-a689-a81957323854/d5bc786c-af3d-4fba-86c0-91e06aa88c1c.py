import robot_resources as r,recording,json
print(recording.start_recording('Elevated empty-gripper rightward camera survey; no grasp'))
with r.hardware() as bus:
 print(json.dumps(r.move(bus,{'shoulder_pan':-25},9,precision=True)))
print(recording.stop_recording(True,'Diagnostic pan reached; no grasp attempted'))