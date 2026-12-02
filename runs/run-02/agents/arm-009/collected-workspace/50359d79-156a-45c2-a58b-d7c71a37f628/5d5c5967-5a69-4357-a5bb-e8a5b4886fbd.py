import robot_resources as r,recording,json,numpy as np
recording.start_recording('Cube2 closedtip reposition to frontface for rearward staging push')
with r.hardware() as bus:
 s=r.state(bus);a=np.array([.28,.10,0]);a=a/np.linalg.norm(a)*np.sin(np.radians(45));a[2]=-np.sqrt(.5)
 sol=r.solve([.28,.10,.04],a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Boundedposition/pushstep; observecontact')