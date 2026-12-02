import robot_resources as r,recording,json
recording.start_recording('Cube2 central sideengagement fixedtip50mm')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.29,.14,.05],s['tip_axis_base'],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Descent only')