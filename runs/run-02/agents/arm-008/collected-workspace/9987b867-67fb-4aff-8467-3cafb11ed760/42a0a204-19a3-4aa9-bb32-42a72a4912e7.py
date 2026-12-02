import robot_resources as r,json,recording
recording.start_recording('Full empty parking arm008 after second handoff placement')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},6,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults']}))
recording.stop_recording(False,'Empty parking only')