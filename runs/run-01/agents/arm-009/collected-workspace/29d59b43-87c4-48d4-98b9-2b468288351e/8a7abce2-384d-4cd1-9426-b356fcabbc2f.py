import robot_resources as r, recording
recording.start_recording('Cube2 approach, no grasp yet')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':-50.59734,'shoulder_lift':-36.86957,'elbow_flex':27.15507,'wrist_flex':55.24423,'wrist_roll':0},4,precision=True)
 print(m)
recording.stop_recording(False,'Approach segment only; grasp not attempted yet')