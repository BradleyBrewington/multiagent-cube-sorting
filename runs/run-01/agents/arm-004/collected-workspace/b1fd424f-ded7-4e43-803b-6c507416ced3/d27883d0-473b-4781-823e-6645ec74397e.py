import robot_resources as r,recording,json
recording.start_recording('Return empty004 to accepted parking after successful cube4 restaging')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':39.43,'gripper':50},10,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Parking only; global order still pending009')