import robot_resources as r,recording,json,numpy as np
recording.start_recording('Bounded descent beside cube 2, more vertical tip')
with r.hardware() as bus:
 s=r.state(bus);sol=r.solve([.15,0,.06],[np.sin(np.pi/9),0,-np.cos(np.pi/9)],s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Side descent')