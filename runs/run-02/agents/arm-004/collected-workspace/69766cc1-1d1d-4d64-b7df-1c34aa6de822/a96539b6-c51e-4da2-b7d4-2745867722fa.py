import robot_resources as r,recording
recording.start_recording('Cube3 adaptive closure for cross-seam handoff')
with r.hardware() as bus:
 g=r.grip(bus)
 print('grip',g)
 print('state',r.state(bus))
recording.stop_recording(False,'Closure feedback pending visual lift verification')