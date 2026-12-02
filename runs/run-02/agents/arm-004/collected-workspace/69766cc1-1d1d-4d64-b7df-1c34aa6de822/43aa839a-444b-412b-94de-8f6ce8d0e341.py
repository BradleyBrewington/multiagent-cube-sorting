import robot_resources as r,recording
recording.start_recording('Empty rightward wrist reconnaissance to identify neighboring station')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':-45},6,precision=True)
 print('precision',m['precision']);print('joints',m['state']['joints']);print('faults',m['state']['faults'])
recording.stop_recording(True,'Empty diagnostic viewing motion only')