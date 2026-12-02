import robot_resources as r, recording
print(recording.start_recording('Empty pan extension for table mapping'))
with r.hardware() as b: print(r.move(b,{'shoulder_pan':-80},seconds=3))
print(recording.stop_recording(success=True,notes='Empty pan survey; no object contact'))