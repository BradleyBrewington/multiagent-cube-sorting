import robot_resources as r, recording, json
recording.start_recording('Move cube 4 rightward for ascending left-to-right ordering')
with r.hardware() as bus:
 print(json.dumps(r.move(bus, {'shoulder_pan':1.59644,'shoulder_lift':-14.21618,'elbow_flex':5.58806,'wrist_flex':58.69217,'wrist_roll':16,'gripper':60}, 10, precision=True)))