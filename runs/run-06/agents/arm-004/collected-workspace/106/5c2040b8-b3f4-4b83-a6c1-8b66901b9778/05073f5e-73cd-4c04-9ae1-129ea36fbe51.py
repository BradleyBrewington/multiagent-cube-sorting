import robot_resources as r, recording
print(recording.start_recording('Empty survey toward neighboring cube'))
with r.hardware() as b: print(r.move(b,{'shoulder_pan':-100},seconds=2))
print(recording.stop_recording(success=True,notes='Empty elevated pan-only sweep'))