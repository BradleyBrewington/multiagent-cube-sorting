import robot_resources as r,recording,json, numpy as np
recording.start_recording('Reduce extended load using tilt40 above cube2')
with r.hardware() as bus:
 s=r.state(bus);a=np.array([.340462,.377292,0]);a=a/np.linalg.norm(a)*np.sin(np.radians(40));a[2]=-np.cos(np.radians(40))
 sol=r.solve([.2642,.23335,.065],a,s['joints'],s['limits'],roll=0,offset=[0,-.023,0]);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],3,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(v['precision']['reached'],'Recovery tiltchange; no grasp')