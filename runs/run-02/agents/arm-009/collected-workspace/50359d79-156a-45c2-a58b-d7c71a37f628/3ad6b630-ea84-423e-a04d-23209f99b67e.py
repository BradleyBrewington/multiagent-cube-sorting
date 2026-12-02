import robot_resources as r,recording,json,numpy as np
recording.start_recording('Cube 2 leftward push 30mm with radial tool axis')
with r.hardware() as bus:
 s=r.state(bus);p=np.array([.22,.07,.04]);a=np.array([p[0],p[1],0.]);a=a/np.linalg.norm(a)*np.sin(np.pi/4);a[2]=-np.cos(np.pi/4);sol=r.solve(p,a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Intermediate push')