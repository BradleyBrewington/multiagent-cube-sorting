import robot_resources as r,recording,json
recording.start_recording('Cube2 sideengagement descent35mm correctedalignment')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2612,.25435,.035],[.481934,.588432,-.649221],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Descent only')