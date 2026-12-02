import robot_resources as r,recording,json
print(recording.start_recording('Return empty arm008 to accepted five-joint parking'))
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},13,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults']}))
print(recording.stop_recording(bool(m['precision']['reached']),'Empty parking after cube2 handoff; grasp verdict previously reported'))