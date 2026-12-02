import robot_resources as r,recording,json,numpy as np
recording.start_recording('Empty tip vertical clearance for left relay realignment')
with r.hardware() as bus:
 s=r.state(bus);p=np.array([.18,-.07,.12]);a=np.array([p[0],p[1],0.]);a=a/np.linalg.norm(a)*.5;a[2]=-np.cos(np.pi/6);sol=r.solve(p,a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Empty lift')