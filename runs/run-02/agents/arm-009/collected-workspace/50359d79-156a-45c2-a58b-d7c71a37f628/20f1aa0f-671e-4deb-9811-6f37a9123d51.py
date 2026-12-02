import robot_resources as r,recording,json
recording.start_recording('Cube2 grasp attempt arm009 after visual side alignment')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2345,.22285,.028],[.340462,.377292,-.861241],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically']
 v=r.move(bus,sol['joints'],2,precision=True);print(json.dumps({'descent':v}))
 if not v['precision']['reached']: raise RuntimeError('Stop before grip due precision')
 g=r.grip(bus);print(json.dumps(g))
recording.stop_recording(False,'Closed effort-regulated grip; retention unverified pending lift')