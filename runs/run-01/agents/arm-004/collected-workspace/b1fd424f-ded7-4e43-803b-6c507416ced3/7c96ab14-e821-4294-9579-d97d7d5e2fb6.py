import robot_resources as r,recording,json
recording.start_recording('Cube4 revised bounded approach to40mm')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-49.465478,'shoulder_lift':13.869208,'elbow_flex':32.912698,'wrist_flex':-16.743016,'wrist_roll':16},4,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Approach only')