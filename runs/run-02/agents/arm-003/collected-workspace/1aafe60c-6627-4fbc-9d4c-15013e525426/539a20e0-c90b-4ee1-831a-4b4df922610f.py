import robot_resources as r,recording
recording.start_recording('Cube3 final visually checked20mm descent and6mm lateral correction')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':8.82986,'shoulder_lift':-10.4649,'elbow_flex':57.29116,'wrist_flex':-6.82207,'wrist_roll':-43},3,precision=True);print(a['precision'])
recording.stop_recording(False,'Alignment only; no grasp yet')