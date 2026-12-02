import robot_resources as r,recording,json
recording.start_recording('Cube4 short materially rearward transfer to closer009 handoff')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-74.507774,'shoulder_lift':17.825647,'elbow_flex':9.246904,'wrist_flex':-7.050087,'wrist_roll':16},6,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Transfer only, placement pending')