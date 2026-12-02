import robot_resources as r,recording
recording.start_recording('Release cube3 safely after aborted seam handoff')
with r.hardware() as bus:
 m=r.move(bus,{'gripper':50},2,precision=True)
 print('precision',m['precision']);print('faults',m['state']['faults'])
recording.stop_recording(False,'Requested sorted handoff incomplete; safe return release')