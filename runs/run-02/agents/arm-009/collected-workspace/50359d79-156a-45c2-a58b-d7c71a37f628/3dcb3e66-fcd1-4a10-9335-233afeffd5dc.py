import robot_resources as r,recording,json
recording.start_recording('Empty same-pan retraction from cube 2 boundary staging')
with r.hardware() as bus:
 s=r.state(bus);v=r.move(bus,{'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},14,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Empty retraction before full parking')