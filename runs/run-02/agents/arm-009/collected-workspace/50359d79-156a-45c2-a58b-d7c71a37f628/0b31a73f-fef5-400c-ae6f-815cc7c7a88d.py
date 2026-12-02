import robot_resources as r,recording,json,numpy as np
recording.start_recording('Closedtip pushapproach adjusttilt60 andlower80mm')
with r.hardware() as bus:
 s=r.state(bus);a=np.array([.29,.26,0]);a=a/np.linalg.norm(a)*np.sin(np.radians(60));a[2]=-.5
 sol=r.solve([.29,.26,.08],a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],4,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(v['precision']['reached'],'Changed tiltto reduceextension; no cubecontact intended')