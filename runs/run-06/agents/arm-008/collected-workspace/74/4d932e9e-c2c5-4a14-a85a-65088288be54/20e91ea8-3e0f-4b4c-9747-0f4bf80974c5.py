import robot_resources as r,recording
print(recording.start_recording('Cube2 effort-limited closure'))
with r.hardware() as b: print(r.grip(b))
print(recording.stop_recording(success=False,notes='Closure only; retention not yet verified by lift.'))