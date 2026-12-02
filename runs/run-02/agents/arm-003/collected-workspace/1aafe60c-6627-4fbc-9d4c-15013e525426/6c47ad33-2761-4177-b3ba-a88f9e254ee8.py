import robot_resources as r,recording
recording.start_recording('Lower retained cube3 at right rear stage to75mm')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':-50.89033,'shoulder_lift':6.87792,'elbow_flex':.83447,'wrist_flex':52.29084,'wrist_roll':-43},3,precision=True);print(a['precision'])
recording.stop_recording(False,'Lowering pending contact observation')