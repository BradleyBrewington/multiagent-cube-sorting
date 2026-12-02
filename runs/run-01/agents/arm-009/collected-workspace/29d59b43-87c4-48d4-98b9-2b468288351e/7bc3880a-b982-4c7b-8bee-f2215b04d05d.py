import robot_resources as r,recording
recording.start_recording('Final accepted empty parking after cube4 approach stopped')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},8,precision=True);print(m['precision']);print(m['state']['joints']);print(m['state']['faults'])
recording.stop_recording(True,'Returned to accepted five-joint empty parking')