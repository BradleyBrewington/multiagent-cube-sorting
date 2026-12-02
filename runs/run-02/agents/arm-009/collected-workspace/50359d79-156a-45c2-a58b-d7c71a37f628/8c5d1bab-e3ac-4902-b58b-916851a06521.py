import robot_resources as r,recording,json
recording.start_recording('Cube2 rearward tabletop push30mm toclear cube4 lane')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.25,.10,.04],s['tip_axis_base'],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Rearwardpushstep, boundaryplacement pending')