import robot_resources as r,recording,json
recording.start_recording('Cube4 revised bounded approach to75mm')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-49.465489,'shoulder_lift':2.968431,'elbow_flex':29.553378,'wrist_flex':-2.482920,'wrist_roll':16},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Approach only')