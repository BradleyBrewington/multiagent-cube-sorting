import robot_resources as r,recording,json
recording.start_recording('Cube1 side grasp adaptive closure')
with r.hardware() as bus:
 g=r.grip(bus);print(json.dumps(g))
recording.stop_recording(success=False,notes='Closure completed; retention check next')