import robot_resources as r, recording,json
recording.start_recording('Cube4 effort-regulated grasp at visually aligned sides')
with r.hardware() as bus:
 print(json.dumps(r.grip(bus)))
recording.stop_recording(False,'Closure complete; retention not yet verified, no lift yet')