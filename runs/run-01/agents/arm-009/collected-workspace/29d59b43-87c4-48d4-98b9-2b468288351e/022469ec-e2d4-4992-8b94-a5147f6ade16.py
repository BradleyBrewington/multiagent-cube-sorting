import robot_resources as r,recording
recording.start_recording('Cube4 final lateral side clearance1.5deg pan')
with r.hardware() as bus:
 s=r.state(bus);m=r.move(bus,{'shoulder_pan':s['joints']['shoulder_pan']+1.5},2,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Final lateral alignment no closure')