import robot_resources as r,recording,json
recording.start_recording('Cube4 third retention lift55mm')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-61.200332,'shoulder_lift':9.334124,'elbow_flex':21.533250,'wrist_flex':-10.859191,'wrist_roll':16},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Lift only; visual verification pending')