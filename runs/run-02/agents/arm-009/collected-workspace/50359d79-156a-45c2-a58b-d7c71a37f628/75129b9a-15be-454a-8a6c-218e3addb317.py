import robot_resources as r,recording,json
recording.start_recording('Correct missed cube2 grasp axial/sidealignment from top evidence')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2502,.21735,.065],[.340462,.377292,-.861241],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Alignment only; no grasp')