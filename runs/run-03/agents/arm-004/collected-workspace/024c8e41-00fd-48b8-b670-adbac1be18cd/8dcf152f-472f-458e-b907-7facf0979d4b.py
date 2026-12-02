import robot_resources as r,recording
recording.start_recording('Close gripper on cube4')
with r.hardware() as bus:
 print(r.grip(bus))
print(recording.stop_recording(success=False,notes='Closure attempted; retention not verified until lift'))