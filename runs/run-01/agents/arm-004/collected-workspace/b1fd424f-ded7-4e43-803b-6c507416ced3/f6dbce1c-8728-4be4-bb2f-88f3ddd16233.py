import robot_resources as r,recording,json
recording.start_recording('Cube4 second grasp retention lift55mm')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-50.518570,'shoulder_lift':-1.277572,'elbow_flex':25.401897,'wrist_flex':5.893419,'wrist_roll':16},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Lift complete, camera verdict next')