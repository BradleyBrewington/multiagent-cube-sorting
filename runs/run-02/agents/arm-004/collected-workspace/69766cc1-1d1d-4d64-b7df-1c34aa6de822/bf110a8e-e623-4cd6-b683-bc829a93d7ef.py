import robot_resources as r,recording
recording.start_recording('Empty rightward reconnaissance second angle')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':-80},5,precision=True);print('precision',m['precision']);print('faults',m['state']['faults'])
recording.stop_recording(True,'Empty viewing motion only')