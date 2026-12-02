import robot_resources as r,recording
recording.start_recording('Transport retained cube3 to right rear handoff clearance')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':-50.89035,'shoulder_lift':8.79152,'elbow_flex':-20.94679,'wrist_flex':72.15849,'wrist_roll':-43},6,precision=True);print(a['precision']);print(a['state']['tip_xyz_m'])
recording.stop_recording(False,'At staging clearance pending lowering')