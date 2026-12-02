import robot_resources as r,recording
recording.start_recording('Clear overhead view for fresh grasp planning')
with r.hardware() as b:
 print(r.move(b,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22},8,precision=True))
recording.stop_recording(success=False,notes='Clear image; ownership retained')