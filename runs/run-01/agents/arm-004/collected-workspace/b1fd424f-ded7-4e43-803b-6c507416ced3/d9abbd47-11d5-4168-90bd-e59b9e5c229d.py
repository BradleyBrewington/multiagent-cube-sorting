import robot_resources as r,recording,json
recording.start_recording('Cube4 revised handoff bounded30mm descent')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-74.507770,'shoulder_lift':25.290759,'elbow_flex':12.205496,'wrist_flex':-17.473790,'wrist_roll':16},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Placement approach only')