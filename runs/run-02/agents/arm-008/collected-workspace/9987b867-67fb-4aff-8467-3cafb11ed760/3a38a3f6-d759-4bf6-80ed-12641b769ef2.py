import robot_resources as r,json,recording
recording.start_recording('Empty wrist pan60 neighboring cube identification')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':60,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},3,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults']}))
recording.stop_recording(False,'Diagnostic only, no grasp')