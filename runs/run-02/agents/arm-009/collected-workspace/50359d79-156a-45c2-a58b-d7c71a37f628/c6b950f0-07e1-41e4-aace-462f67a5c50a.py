import robot_resources as r,recording,json
recording.start_recording('Cube 2 bounded leftward push behind cube 4')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.22,.07,.04],s['tip_axis_base'],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Intermediate leftward push; verify visually')