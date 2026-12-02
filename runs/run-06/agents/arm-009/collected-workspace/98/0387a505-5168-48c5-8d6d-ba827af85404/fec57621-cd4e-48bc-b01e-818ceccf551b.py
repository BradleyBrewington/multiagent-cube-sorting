import robot_resources as r,recording
recording.start_recording('Secure cube2 deeper grasp')
with r.hardware() as b: print(r.grip(b))
recording.stop_recording(success=False,notes='Closure feedback requires visual retention test')