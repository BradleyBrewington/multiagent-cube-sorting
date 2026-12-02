import robot_resources as r,recording
recording.start_recording('Empty upward recovery after cube4 approach tracking stop')
with r.hardware() as bus:
 s=r.state(bus);m=r.move(bus,{'shoulder_lift':s['joints']['shoulder_lift']-8},4,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(True,'Upward empty retreat; no grasp')