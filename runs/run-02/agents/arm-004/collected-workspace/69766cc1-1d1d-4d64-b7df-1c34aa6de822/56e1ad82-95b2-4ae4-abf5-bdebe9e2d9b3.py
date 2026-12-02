import robot_resources as r,numpy as np,recording
recording.start_recording('Empty retreat from placed cube1')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.275,-.185,.13],s['joints'],s['limits'],tilt=50,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],4,precision=True);print('precision',m['precision']);print('state',m['state'])
recording.stop_recording(True,'Empty arm retreat only, not grasp attempt')