import robot_resources as r,recording,json
recording.start_recording('Empty lift to inspect boundary staging cube 2')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.105,-.21,.10],[0,0,-1],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Boundary inspection lift')