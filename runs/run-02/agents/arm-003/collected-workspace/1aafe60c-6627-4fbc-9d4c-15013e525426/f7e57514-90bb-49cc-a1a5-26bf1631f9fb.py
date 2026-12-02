import robot_resources as r,recording
recording.start_recording('Cube3 revised tilt30 approach at120mm midpoint')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':11.3029,'shoulder_lift':-8.80646,'elbow_flex':.37311,'wrist_flex':68.43716,'wrist_roll':-43,'gripper':55},11,precision=True);print(a['precision'])
recording.stop_recording(False,'Approach only')