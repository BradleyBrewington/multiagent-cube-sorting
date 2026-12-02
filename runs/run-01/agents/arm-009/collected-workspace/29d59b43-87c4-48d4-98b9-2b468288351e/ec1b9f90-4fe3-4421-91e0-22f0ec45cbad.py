import robot_resources as r,recording
recording.start_recording('Cube4 wrist-only8deg final side-height alignment')
with r.hardware() as bus:
 s=r.state(bus);m=r.move(bus,{'wrist_flex':s['joints']['wrist_flex']+8},3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Alignment only no closure')