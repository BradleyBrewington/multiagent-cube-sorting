import robot_resources as r,recording,json
recording.start_recording('Return empty arm004 to accepted five-joint parking pose')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':39.43,'gripper':50},9,precision=True)
 print(json.dumps({'precision':out['precision'],'state':out['state']}))
recording.stop_recording(False,'Recovery parking; cube4 staged, sorting not verified complete')