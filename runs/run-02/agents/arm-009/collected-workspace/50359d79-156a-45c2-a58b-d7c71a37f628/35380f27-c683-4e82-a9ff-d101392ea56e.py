import robot_resources as r,recording,json,numpy as np
recording.start_recording('Empty lift clear of staged cube 2 and raised seam')
with r.hardware() as bus:
 s=r.state(bus);pan=np.deg2rad(s['joints']['shoulder_pan']);t=np.deg2rad(25);a=[np.sin(t)*np.cos(pan),-np.sin(t)*np.sin(pan),-np.cos(t)];sol=r.solve([.09,-.235,.12],a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Empty clearance lift for handoff inspection')