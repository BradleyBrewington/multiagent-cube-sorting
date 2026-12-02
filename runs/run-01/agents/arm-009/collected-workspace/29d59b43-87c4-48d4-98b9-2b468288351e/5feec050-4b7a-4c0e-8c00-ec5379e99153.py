import robot_resources as r,recording
recording.start_recording('Cube4 bounded18mm forward-axis side approach from observed gap')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':67.73617,'shoulder_lift':50.503805,'elbow_flex':-34.604528,'wrist_flex':20.891932,'wrist_roll':0},4,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Alignment only; no closure')