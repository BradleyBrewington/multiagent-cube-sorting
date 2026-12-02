import robot_resources as r,recording
recording.start_recording('Cube4 bounded wrist-only8deg lower/shorten visual alignment')
with r.hardware() as bus:
 s=r.state(bus);m=r.move(bus,{'wrist_flex':s['joints']['wrist_flex']+8},3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Visual alignment only; no closure')