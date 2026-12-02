import robot_resources as r, recording, json
recording.start_recording('Cube4 bounded approach to 60mm reference height')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':1.5964815,'shoulder_lift':-11.672675,'elbow_flex':33.139526,'wrist_flex':28.597208,'wrist_roll':16},3,precision=True)
 print(json.dumps(out))
recording.stop_recording(False,'Approach only; no grasp yet')