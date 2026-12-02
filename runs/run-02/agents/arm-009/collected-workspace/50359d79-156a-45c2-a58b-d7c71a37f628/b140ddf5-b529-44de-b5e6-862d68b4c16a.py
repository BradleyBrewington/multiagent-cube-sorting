import robot_resources as r,recording,json
recording.start_recording('Cube2 thirdgrasp from central measured sidecontact')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.29,.14,.035],s['tip_axis_base'],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
 if not v['precision']['reached']:raise RuntimeError('Stop before grasp, precisionnotreached')
 print(json.dumps(r.grip(bus)))
recording.stop_recording(False,'Closure only, retention needslift')