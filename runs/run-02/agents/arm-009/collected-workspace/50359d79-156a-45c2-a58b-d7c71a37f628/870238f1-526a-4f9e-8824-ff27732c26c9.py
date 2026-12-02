import robot_resources as r,recording,json
recording.start_recording('Cube2 tabletop push30mm left clear ofcube4')
with r.hardware() as bus:
 s=r.state(bus);a=s['tip_axis_base'];sol=r.solve([.29,.20,.035],a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Pushstep, finalplacement pending')