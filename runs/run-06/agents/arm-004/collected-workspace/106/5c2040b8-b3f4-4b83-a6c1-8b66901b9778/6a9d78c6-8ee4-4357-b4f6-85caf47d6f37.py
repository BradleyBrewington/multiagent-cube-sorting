import robot_resources as r, recording
print(recording.start_recording('Empty elevated pan survey to map adjacent sorting stations'))
with r.hardware() as b:
 for a in [-10,-30,-50]: print(r.move(b,{'shoulder_pan':a},seconds=2))
print('Holding at pan -50')