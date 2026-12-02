import robot_resources as r,recording,json,numpy as np
recording.start_recording('Cube2 sideapproach tilt50 reduce shoulder extension')
with r.hardware() as bus:
 s=r.state(bus);a=np.array([.42994,.47824,0]);a=a/np.linalg.norm(a)*np.sin(np.radians(50));a[2]=-np.cos(np.radians(50))
 sol=r.solve([.2612,.25435,.055],a,s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(v['precision']['reached'],'Changed orientation to reduce extension, no grasp')