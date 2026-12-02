import robot_resources as r,recording,json
recording.start_recording('Cube2 relay009 initial high approach, no grasp yet')
with r.hardware() as bus:
 v=r.move(bus,{'shoulder_pan':-47.93652748647901,'shoulder_lift':37.360645225678674,'elbow_flex':-73.82451981022744,'wrist_flex':95.92072615416093,'wrist_roll':0},20,precision=True);print(json.dumps(v))
recording.stop_recording(False,'High approach only; grasp retention not yet attempted')