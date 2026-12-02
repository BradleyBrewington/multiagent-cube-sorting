import robot_resources as r,recording
recording.start_recording('Cube3 final20mm descent with4mm outward clearance correction')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':12.1984,'shoulder_lift':-.56723,'elbow_flex':32.71787,'wrist_flex':27.85314,'wrist_roll':-43},3,precision=True);print(a['precision'])
recording.stop_recording(False,'Aligned for closure; no grasp yet')