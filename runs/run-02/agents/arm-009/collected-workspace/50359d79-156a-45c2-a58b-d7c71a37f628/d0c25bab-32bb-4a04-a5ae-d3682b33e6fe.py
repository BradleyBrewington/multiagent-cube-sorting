import robot_resources as r,recording,json
recording.start_recording('Lift empty vertical tip for rear-left cube 2 realignment')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.15,-.12,.10],[0,0,-1],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Empty lift')