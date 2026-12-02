import robot_resources as r,recording,json
recording.start_recording('Cube4 revised 60degree approach for short rear-right restaging')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-49.465502,'shoulder_lift':-5.03463,'elbow_flex':18.677003,'wrist_flex':16.396516,'wrist_roll':16,'gripper':60},12,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Approach only, no grasp yet')