import robot_resources as r,recording,json
recording.start_recording('Adaptive broadside grasp cube4')
with r.hardware() as bus:
 g=r.grip(bus);print(json.dumps(g))
recording.stop_recording(success=False,notes='Cube4 closure; retention verification next')