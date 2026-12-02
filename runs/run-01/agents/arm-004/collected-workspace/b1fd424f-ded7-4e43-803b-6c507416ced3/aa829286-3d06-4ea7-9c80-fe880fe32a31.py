import robot_resources as r,recording,json
recording.start_recording('Cube4 bounded8mm lateral visual side alignment')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-61.200321,'shoulder_lift':26.501052,'elbow_flex':24.429821,'wrist_flex':-30.922691,'wrist_roll':16},3,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Alignment only')