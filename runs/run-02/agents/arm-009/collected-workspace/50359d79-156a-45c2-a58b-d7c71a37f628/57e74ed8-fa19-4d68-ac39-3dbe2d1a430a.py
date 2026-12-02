import robot_resources as r,recording,json
recording.start_recording('Empty arm009 raise wrist view of left neighboring cubes')
with r.hardware() as bus:
 v=r.move(bus,{'shoulder_pan':65,'wrist_flex':15},2.5,precision=True);print(json.dumps(v))
recording.stop_recording(v['precision']['reached'],'Diagnostic only, no grasp')