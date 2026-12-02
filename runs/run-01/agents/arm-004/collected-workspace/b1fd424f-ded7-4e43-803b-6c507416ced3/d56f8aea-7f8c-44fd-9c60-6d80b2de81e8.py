import robot_resources as r,recording,json
recording.start_recording('Lift retained cube4 to transit clearance')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':1.59644,'shoulder_lift':-14.21618,'elbow_flex':5.58806,'wrist_flex':58.69217,'wrist_roll':16},3,precision=True)
 print(json.dumps({'precision':out['precision'],'state':out['state']}))
recording.stop_recording(False,'Transit segment only, placement pending')