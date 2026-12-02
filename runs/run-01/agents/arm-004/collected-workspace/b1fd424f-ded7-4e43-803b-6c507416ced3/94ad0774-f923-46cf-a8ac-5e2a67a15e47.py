import robot_resources as r,recording,json
recording.start_recording('Fold empty004 inward before final parking')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-74.505448,'shoulder_lift':-40,'elbow_flex':40,'wrist_flex':40,'wrist_roll':15.956044},8,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Recovery only')