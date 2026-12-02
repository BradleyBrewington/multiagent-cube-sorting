import robot_resources as r,recording
recording.start_recording('Effort regulated cube1 grasp')
with r.hardware() as b: print(r.grip(b))
recording.stop_recording(success=False,notes='Grasp controller result; visual lift verification still required')