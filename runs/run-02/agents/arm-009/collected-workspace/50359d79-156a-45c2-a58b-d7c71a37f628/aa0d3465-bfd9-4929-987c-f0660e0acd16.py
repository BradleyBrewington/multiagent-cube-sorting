import robot_resources as r,recording,json,numpy as np
recording.start_recording('Empty high alignment to right of rear cube 2')
with r.hardware() as bus:
 s=r.state(bus);p=np.array([.13,-.04,.10]);a=np.array([p[0],p[1],0.]);a=a/np.linalg.norm(a)*np.sin(np.pi/9);a[2]=-np.cos(np.pi/9);sol=r.solve(p,a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],7,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'High side alignment')