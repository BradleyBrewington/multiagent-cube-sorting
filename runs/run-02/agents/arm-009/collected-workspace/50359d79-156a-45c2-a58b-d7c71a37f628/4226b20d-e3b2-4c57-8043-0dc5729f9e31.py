import robot_resources as r,recording,json
recording.start_recording('Reopen and retreat from empty failed cube2 grasp')
with r.hardware() as bus:
 print(json.dumps(r.move(bus,{'gripper':50},2,precision=True)))
 s=r.state(bus);sol=r.solve([.2345,.22285,.065],[.340462,.377292,-.861241],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps(v))
recording.stop_recording(v['precision']['reached'],'Empty retreat to reobserve sidealignment')