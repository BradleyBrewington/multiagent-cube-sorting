import robot_resources as r,json,recording
recording.start_recording('Empty wrist leftward reconnaissance pan45 to identify neighboring table')
with r.hardware() as bus:
 target={'shoulder_pan':45,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50}
 m=r.move(bus,target,5,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Diagnostic only; no cube contact')