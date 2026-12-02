import robot_resources as r,recording,json
recording.start_recording('Cube 2 bounded diagonal side push 20mm left, 15mm rear')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.105,-.21,.035],[0,0,-1],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Intermediate boundary push')