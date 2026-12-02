import robot_resources as r,recording
recording.start_recording('Transfer retained cube2 above table to left of3')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':39.206865,'shoulder_lift':-2.630851,'elbow_flex':-3.695289,'wrist_flex':51.331815,'wrist_roll':0},13,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(True,'Transfer segment with previously visually verified retained2; final placement pending')