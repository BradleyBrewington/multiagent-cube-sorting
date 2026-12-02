import robot_resources as r,recording
with r.hardware() as bus:
 recording.start_recording('Empty elevated leftward wrist survey to establish cube order')
 print(r.move(bus,{'shoulder_pan':70},seconds=7,precision=True))
