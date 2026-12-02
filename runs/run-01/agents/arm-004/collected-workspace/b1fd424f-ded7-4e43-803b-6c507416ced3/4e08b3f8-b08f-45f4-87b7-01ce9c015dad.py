import robot_resources as r,recording,json
recording.start_recording('Cube4 6mm lateral visual alignment toward near side')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-50.518554,'shoulder_lift':14.032525,'elbow_flex':32.688426,'wrist_flex':-16.703206,'wrist_roll':16},2,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Alignment only')