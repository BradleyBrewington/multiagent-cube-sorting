import robot_resources as r,recording,json
recording.start_recording('Empty arm009 left scan pan60')
with r.hardware() as bus:
 v=r.move(bus,{'shoulder_pan':60},4,precision=True);print(json.dumps(v))
recording.stop_recording(v['precision']['reached'],'Diagnostic only, no grasp')