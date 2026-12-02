import robot_resources as r,recording,json
recording.start_recording('Cube2 axial correction20mm forward from missed grasp evidence')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2642,.23335,.065],[.340462,.377292,-.861241],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Axial alignment only, no grasp')