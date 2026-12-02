import robot_resources as r,recording,json
recording.start_recording('Retract empty arm inward before parking')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':-51.56,'shoulder_lift':-40,'elbow_flex':40,'wrist_flex':40,'wrist_roll':15.87},7,precision=True)
 print(json.dumps({'precision':out['precision'],'state':out['state']}))
recording.stop_recording(False,'Recovery inward retraction only')