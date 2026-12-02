import robot_resources as r,recording,json
recording.start_recording('Cube4 short rear-right transfer to arm009 overlap at100mm')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-63.254754,'shoulder_lift':10.093565,'elbow_flex':8.50943,'wrist_flex':11.430367,'wrist_roll':16},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Transfer only; placement pending')