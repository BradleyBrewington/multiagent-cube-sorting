import robot_resources as r,recording,json
recording.start_recording('Cube2 bounded lowcontact push20mm left')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.29,.23,.035],[.626782,.590595,-.508272],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Pushstep completed, visual result pending')