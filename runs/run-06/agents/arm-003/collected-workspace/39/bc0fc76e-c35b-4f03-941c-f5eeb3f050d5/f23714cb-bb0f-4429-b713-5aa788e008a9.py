import robot_resources as r,recording
with r.hardware() as bus:
 recording.start_recording('Park after empty leftward survey')
 print(r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':-20,'gripper':50},seconds=8,precision=True))
 recording.stop_recording(success=True,notes='Survey found black cubes on preceding table; no red numbered cubes to left.')