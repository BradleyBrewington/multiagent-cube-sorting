import robot_resources as r,recording
recording.start_recording('Cube3 tilt30 bounded descent to45mm midpoint')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':11.30295,'shoulder_lift':-5.33602,'elbow_flex':28.92982,'wrist_flex':36.41001,'wrist_roll':-43},3,precision=True);print(a['precision'])
recording.stop_recording(False,'Descent only')