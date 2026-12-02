import robot_resources as r,recording,json
recording.start_recording('Raise and reposition to side of relocalized cube2')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2612,.25435,.075],[.42994,.47824,-.76579],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(v['precision']['reached'],'Raised visualsidealignment')