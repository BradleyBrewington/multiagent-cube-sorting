import robot_resources as r,recording
recording.start_recording('Effort regulated cube1 grasp after overload relief')
with r.hardware() as b:
 g=r.grip(b);print(g)
recording.stop_recording(success=False,notes='Controller grasp before visual lift verification')