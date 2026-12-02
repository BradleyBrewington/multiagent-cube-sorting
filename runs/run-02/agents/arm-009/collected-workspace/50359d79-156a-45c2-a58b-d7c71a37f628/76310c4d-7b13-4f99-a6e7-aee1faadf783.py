import robot_resources as r,recording,json
recording.start_recording('Cube 2 leftward push 30mm, preserving seam clearance')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.12,-.19,.035],[0,0,-1],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Intermediate push before boundary')