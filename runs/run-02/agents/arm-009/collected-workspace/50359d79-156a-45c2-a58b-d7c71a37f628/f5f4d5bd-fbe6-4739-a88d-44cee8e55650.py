import robot_resources as r,recording,json,numpy as np
recording.start_recording('Recover inspection posture away from wrist joint limit')
with r.hardware() as bus:
 s=r.state(bus);pan=np.deg2rad(s['joints']['shoulder_pan']);t=np.deg2rad(20);a=[np.sin(t)*np.cos(pan),-np.sin(t)*np.sin(pan),-np.cos(t)];sol=r.solve([.105,-.21,.10],a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Changed orientation, not retry of limit target')