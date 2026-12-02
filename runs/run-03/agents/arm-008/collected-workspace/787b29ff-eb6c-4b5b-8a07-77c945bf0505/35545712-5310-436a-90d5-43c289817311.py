import robot_resources as r,recording
recording.start_recording('Cube4 adaptive grasp')
with r.hardware() as b: print(r.grip(b))
recording.stop_recording(success=False,notes='Grasp pending lift verification')