import robot_resources as r,json,recording
recording.start_recording('Empty full five-joint parking after cube2 restage')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},6,precision=True)
 print(json.dumps({'precision':m['precision'],'faults':m['state']['faults'],'joints':m['state']['joints']}))
recording.stop_recording(False,'Parking only; no grasp attempt.')