import robot_resources as r,recording,json
recording.start_recording('Cube2 lowcontact approach with10mm left movement')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.29,.25,.055],[.616315,.597013,-.513548],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Boundedcontact step; observe cube displacement')