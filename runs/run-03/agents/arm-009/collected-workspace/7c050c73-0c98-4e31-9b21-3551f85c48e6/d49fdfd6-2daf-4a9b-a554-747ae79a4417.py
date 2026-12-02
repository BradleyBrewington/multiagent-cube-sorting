import robot_resources as r,recording,json
recording.start_recording('Adaptive grasp cube1')
with r.hardware() as bus:
 print(json.dumps(r.grip(bus)))
recording.stop_recording(success=False,notes='Adaptive closure; retention not yet tested')