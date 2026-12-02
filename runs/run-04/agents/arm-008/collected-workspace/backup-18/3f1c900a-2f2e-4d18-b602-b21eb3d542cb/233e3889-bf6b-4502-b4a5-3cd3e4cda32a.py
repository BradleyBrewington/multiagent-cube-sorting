import robot_resources as r,recording
recording.start_recording('Cube2 effort-regulated closure')
with r.hardware() as bus:
 g=r.grip(bus);print(g)
print(recording.stop_recording(success=True,notes='Closure completed; retention not yet verified'))