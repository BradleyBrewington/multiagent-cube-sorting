import robot_resources as r,recording,json
recording.start_recording('Empty recovery retreat after missed cube2 grasp')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.24,.23,.14],[.481934,.588432,-.649221],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(v['precision']['reached'],'Empty highretreat, cube2 remains ontable')