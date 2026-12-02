import robot_resources as r,recording
recording.start_recording('Cube3 second descent25mm for deeper side engagement')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':10.10288,'shoulder_lift':-1.48443,'elbow_flex':52.95868,'wrist_flex':-11.47034,'wrist_roll':-43},3,precision=True);print(a['precision'])
recording.stop_recording(False,'Descent only, no closure')