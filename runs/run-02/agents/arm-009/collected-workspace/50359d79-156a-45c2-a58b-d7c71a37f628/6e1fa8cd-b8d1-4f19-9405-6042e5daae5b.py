import robot_resources as r,recording,json,numpy as np
recording.start_recording('Closed tip side approach cube 2, 20mm left and 25mm down')
with r.hardware() as bus:
 s=r.state(bus);p=np.array([.18,.08,.035]);a=np.array([p[0],p[1],0.]);a=a/np.linalg.norm(a)*.5;a[2]=-np.cos(np.pi/6);sol=r.solve(p,a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Side approach')