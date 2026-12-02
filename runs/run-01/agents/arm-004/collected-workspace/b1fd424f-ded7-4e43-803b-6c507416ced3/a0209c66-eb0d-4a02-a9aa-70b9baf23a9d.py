import robot_resources as r,recording,json
recording.start_recording('Cube4 third restaging revised70degree elevated approach')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-59.895232,'shoulder_lift':4.968087,'elbow_flex':18.015170,'wrist_flex':-2.958285,'wrist_roll':16,'gripper':60},13,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Approach only')