import robot_resources as r,recording,json
recording.start_recording('Return empty arm009 from left reconnaissance to accepted parking')
with r.hardware() as bus:
 v=r.move(bus,{'shoulder_pan':30,'wrist_flex':25.23},5,precision=True);print(json.dumps(v))
 if not v['precision']['reached']: raise RuntimeError('Stop before final parking; intermediate precision not reached')
 v=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},3,precision=True);print(json.dumps(v))
recording.stop_recording(v['precision']['reached'],'Empty diagnostic return; no grasp attempted')