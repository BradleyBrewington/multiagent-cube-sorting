import robot_resources as r,recording
recording.start_recording('Park empty arm after unsuccessful seam approach')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':39.43,'gripper':50},14,precision=True)
 print('precision',m['precision']);print('joints',m['state']['joints']);print('faults',m['state']['faults'])
recording.stop_recording(False,'No cube2 grasp attempted; arm parked')