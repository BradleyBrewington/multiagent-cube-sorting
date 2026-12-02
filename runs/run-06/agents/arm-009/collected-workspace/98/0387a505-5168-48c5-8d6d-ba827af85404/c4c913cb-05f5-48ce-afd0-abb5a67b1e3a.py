import robot_resources as r,recording
recording.start_recording('Grasp cube1')
with r.hardware() as b:
 print(r.grip(b))
recording.stop_recording(success=False,notes='Closure complete; pending lift verification')