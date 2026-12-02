import robot_resources as r,recording
recording.start_recording('Grasp cube 3 and stage at right rear boundary for ascending spatial order')
with r.hardware() as bus:
 print(r.move(bus,{'shoulder_pan':10.1843,'shoulder_lift':-29.1155,'elbow_flex':25.4236,'wrist_flex':43.6962,'wrist_roll':-45,'gripper':65},8,precision=True))