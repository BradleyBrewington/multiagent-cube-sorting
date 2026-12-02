import robot_resources as r,recording
recording.start_recording('Cube4 visual lateral approach3deg pan toward cube')
with r.hardware() as bus:
 s=r.state(bus);m=r.move(bus,{'shoulder_pan':s['joints']['shoulder_pan']+3},3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Alignment only no closure')