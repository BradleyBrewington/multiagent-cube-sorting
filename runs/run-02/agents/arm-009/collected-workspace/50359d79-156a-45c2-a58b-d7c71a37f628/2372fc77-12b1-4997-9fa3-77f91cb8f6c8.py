import robot_resources as r,recording,json
recording.start_recording('Boundary side approach down 40mm beside cube 2')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.09,-.17,.06],s['tip_axis_base'],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Bounded side descent')