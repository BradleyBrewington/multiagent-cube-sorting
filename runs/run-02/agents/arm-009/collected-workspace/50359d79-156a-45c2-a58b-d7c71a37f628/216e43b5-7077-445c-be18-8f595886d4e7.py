import robot_resources as r,recording,json
recording.start_recording('Cube2 relay009 visual descent to80mm')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2502,.21735,.08],[.340462,.377292,-.861241],s['joints'],s['limits'],roll=0,offset=[0,-.023,0])
 print(json.dumps(sol));assert sol['usable_kinematically']
 v=r.move(bus,sol['joints'],6,precision=True);print(json.dumps(v))
recording.stop_recording(False,'Descent only; no grasp yet')