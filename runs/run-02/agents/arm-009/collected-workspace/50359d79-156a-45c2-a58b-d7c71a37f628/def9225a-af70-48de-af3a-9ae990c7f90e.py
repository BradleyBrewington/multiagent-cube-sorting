import robot_resources as r,recording,json
recording.start_recording('Cube2 approach recovery inward7mm to reduce extended tracking load')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2345,.22285,.05],[.340462,.377292,-.861241],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically']
 v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps(v))
recording.stop_recording(v['precision']['reached'],'Recovery positioning, no grasp')