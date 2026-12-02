import robot_resources as r,recording,json
recording.start_recording('Cube4 third restaging bounded descent to45mm')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-59.895216,'shoulder_lift':26.325426,'elbow_flex':24.724638,'wrist_flex':-31.025092,'wrist_roll':16},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Approach only')