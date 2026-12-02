import robot_resources as r,recording,json
recording.start_recording('Empty arm009 left scan pan80')
with r.hardware() as bus:
 v=r.move(bus,{'shoulder_pan':80},3,precision=True);print(json.dumps(v))
recording.stop_recording(v['precision']['reached'],'Diagnostic only, no grasp')