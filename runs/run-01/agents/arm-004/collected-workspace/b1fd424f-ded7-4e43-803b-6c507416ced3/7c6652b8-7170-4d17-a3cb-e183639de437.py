import robot_resources as r,recording,json
recording.start_recording('Retract empty jaw 55mm along negative tool axis away from placed cube4')
with r.hardware() as bus:
 out=r.move(bus,{'shoulder_pan':-51.560394,'shoulder_lift':6.556136,'elbow_flex':-6.256301,'wrist_flex':58.117748,'wrist_roll':15.86813},4,precision=True)
 print(json.dumps({'precision':out['precision'],'state':out['state']}))
recording.stop_recording(False,'Recovery retraction only; sorting incomplete')