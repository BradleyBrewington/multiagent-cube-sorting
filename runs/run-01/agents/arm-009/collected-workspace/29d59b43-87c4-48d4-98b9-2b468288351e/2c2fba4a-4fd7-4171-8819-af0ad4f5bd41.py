import robot_resources as r,recording
recording.start_recording('Cube4 revised forward tabletop insertion with higher fingertip and65deg tilt')
with r.hardware() as bus:
 r.move(bus,{'gripper':50},2,precision=True)
 m=r.move(bus,{'shoulder_pan':69.406662,'shoulder_lift':57.279235,'elbow_flex':-37.300144,'wrist_flex':5.021291,'wrist_roll':0},4,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Revised approach only no closure')