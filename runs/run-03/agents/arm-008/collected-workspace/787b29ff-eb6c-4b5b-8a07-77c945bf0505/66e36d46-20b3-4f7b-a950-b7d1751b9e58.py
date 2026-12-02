import robot_resources as r,recording
recording.start_recording('Close jaws around cube1')
with r.hardware() as b: print(r.move(b,{'gripper':22},3))
recording.stop_recording(success=False,notes='Closure pending lift verification')