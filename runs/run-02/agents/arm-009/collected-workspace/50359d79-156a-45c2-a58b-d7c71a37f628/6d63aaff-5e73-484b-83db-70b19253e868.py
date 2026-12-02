import robot_resources as r,recording,json
recording.start_recording('Cube2 corrected grasp descent45mm')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.2642,.23335,.045],[.42994,.47824,-.76579],s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Descent only')