import robot_resources as r,recording
recording.start_recording('Transport retained cube3 rightward via clear central waypoint')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':-14.14867,'shoulder_lift':-19.23416,'elbow_flex':10.79217,'wrist_flex':68.44651,'wrist_roll':-43},5,precision=True);print(a['precision'])
recording.stop_recording(False,'Transport intermediate; stage not reached')