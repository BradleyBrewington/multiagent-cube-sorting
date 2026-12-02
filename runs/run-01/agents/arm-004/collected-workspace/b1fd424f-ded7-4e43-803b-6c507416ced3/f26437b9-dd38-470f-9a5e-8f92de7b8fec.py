import robot_resources as r,recording,json
recording.start_recording('Empty staged retraction before parking')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-63.252702,'shoulder_lift':-40,'elbow_flex':40,'wrist_flex':40,'wrist_roll':15.956044},6,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Recovery only')