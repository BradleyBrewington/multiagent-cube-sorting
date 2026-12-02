import robot_resources as r, recording
recording.start_recording('Cube3 adaptive grasp closure')
with r.hardware() as bus: print(r.grip(bus))
recording.stop_recording(success=False,notes='Closure only; retention not yet verified')