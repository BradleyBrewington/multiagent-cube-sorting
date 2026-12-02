import robot_resources as r,recording,json
recording.start_recording('Lower cube4 50mm above clear staging table')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':-51.588406,'shoulder_lift':17.482282,'elbow_flex':-12.038322,'wrist_flex':44.598314,'wrist_roll':16},4,precision=True)
 print(json.dumps({'precision':out['precision'],'state':out['state']}))
recording.stop_recording(False,'Placement approach only')