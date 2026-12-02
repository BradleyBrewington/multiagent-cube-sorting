import robot_resources as r,recording,json
recording.start_recording('Empty parked arm009 left wrist reconnaissance; no cube contact')
with r.hardware() as bus:
 print(json.dumps(r.state(bus)))
 print(json.dumps(r.move(bus,{'shoulder_pan':30},2,precision=True)))
recording.stop_recording(True,'Diagnostic pan30; no grasp attempted')