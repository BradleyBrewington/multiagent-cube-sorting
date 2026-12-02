import robot_resources as r,recording
recording.start_recording('Cube2 full sidewall closure')
with r.hardware() as b:
 print(r.grip(b))
recording.stop_recording(success=False,notes='Contact evidence only; lift verification next')