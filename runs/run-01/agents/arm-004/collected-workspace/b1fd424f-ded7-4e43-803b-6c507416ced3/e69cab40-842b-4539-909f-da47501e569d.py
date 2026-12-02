import robot_resources as r, recording, json
recording.start_recording('Cube4 final bounded descent 25mm')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':1.596496,'shoulder_lift':-6.146767,'elbow_flex':38.866756,'wrist_flex':17.344071,'wrist_roll':16},3,precision=True)
 print(json.dumps(out))
recording.stop_recording(False,'Alignment segment only; no closure yet')