import robot_resources as r,recording
recording.start_recording('Cube3 stage bounded20mm lowering toward support')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':-50.89033,'shoulder_lift':8.55305,'elbow_flex':7.23411,'wrist_flex':44.21607,'wrist_roll':-43},3,precision=True);print(a['precision']);print(a['state']['tip_xyz_m'])
recording.stop_recording(False,'Lowered20mm; support check next')