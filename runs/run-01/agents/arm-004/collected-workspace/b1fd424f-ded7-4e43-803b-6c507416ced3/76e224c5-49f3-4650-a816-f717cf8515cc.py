import robot_resources as r,recording,json
recording.start_recording('Transfer retained cube4 to clear right staging above table')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':-51.588420,'shoulder_lift':22.673604,'elbow_flex':-41.411911,'wrist_flex':68.780580,'wrist_roll':16},8,precision=True)
 print(json.dumps({'precision':out['precision'],'state':out['state']}))
recording.stop_recording(False,'Transport segment only; placement pending')