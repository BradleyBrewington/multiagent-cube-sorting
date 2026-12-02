import robot_resources as r,recording
recording.start_recording('Return empty arm003 to accepted5joint parking after successful3stage')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':-20,'gripper':50},14,precision=True);print(a['precision'])
recording.stop_recording(False,'Empty parking; successful3stage reported separately')