import robot_resources as r, recording, json
recording.start_recording('Cube4 bounded approach from 130mm to 90mm reference height')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':1.5964645,'shoulder_lift':-15.0138635,'elbow_flex':23.431132,'wrist_flex':41.64679,'wrist_roll':16},3,precision=True)
 print(json.dumps(out))
recording.stop_recording(False,'Approach segment only; no grasp attempted, visual check follows')