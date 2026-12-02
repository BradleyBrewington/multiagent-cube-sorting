import robot_resources as r,recording,json,numpy as np
recording.start_recording('Empty high right-side alignment for cube 2')
with r.hardware() as bus:
 s=r.state(bus);p=np.array([.15,0,.12]);a=np.array([.5,0,-np.cos(np.pi/6)]);sol=r.solve(p,a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],5,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'High alignment')