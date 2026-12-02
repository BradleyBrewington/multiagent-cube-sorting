import robot_resources as r,recording,json
recording.start_recording('Cube2 visual lateral alignment and60mm height')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2395,.22785,.06],[.340462,.377292,-.861241],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically']
 v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps(v))
recording.stop_recording(False,'Alignment/descent only, no grasp yet')