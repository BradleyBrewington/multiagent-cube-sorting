import robot_resources as r,recording
recording.start_recording('Approach cube4 from above at75deg tilt, open jaws')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':65.158975,'shoulder_lift':36.122849,'elbow_flex':-26.002081,'wrist_flex':4.88158,'wrist_roll':0},6,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Approach only; no grasp yet')