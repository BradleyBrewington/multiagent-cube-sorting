import robot_resources as r,recording,json
recording.start_recording('Cube2 bounded push approach from right with closed empty jaws')
with r.hardware() as bus:
 r.move(bus,{'gripper':0},2)
 v=r.move(bus,{'shoulder_pan':-44.1419804865,'shoulder_lift':29.5652543567,'elbow_flex':-35.3724940844,'wrist_flex':45.8299092890,'wrist_roll':0},18,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Approach only; push not yetmade')