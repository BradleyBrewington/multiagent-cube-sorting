import robot_resources as r,recording,json
recording.start_recording('Empty arm009 staged parking after unsuccessful cube2 boundary pickup')
with r.hardware() as bus:
 v=r.move(bus,{'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},14,precision=True);print(json.dumps({'stage':v['precision'],'state':v['state']}))
 if not v['precision']['reached']: raise RuntimeError('Stop retractedpose not reached')
 v=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},9,precision=True);print(json.dumps({'park':v['precision'],'state':v['state']}))
recording.stop_recording(v['precision']['reached'],'Empty fullparking after two failed boundarygrasps')