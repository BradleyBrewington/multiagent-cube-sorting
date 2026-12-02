import robot_resources as r,recording
recording.start_recording('Release cube2 at current low-clearance handoff without descending')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':42},3));print(r.move(bus,{'gripper':50},2))
recording.stop_recording(success=False,notes='Cube2 released; inspect placement before retreat')