import robot_resources as r,recording
recording.start_recording('Cube3 visually bounded descent to55mm nominal midpoint')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':10.1702,'shoulder_lift':-18.09583,'elbow_flex':53.91868,'wrist_flex':4.18132,'wrist_roll':-43},3,precision=True)
 print(a['precision'])
recording.stop_recording(False,'Descent only; no grasp yet')