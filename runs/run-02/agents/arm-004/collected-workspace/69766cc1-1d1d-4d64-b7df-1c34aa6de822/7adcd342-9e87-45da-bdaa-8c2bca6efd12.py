import robot_resources as r,numpy as np,recording
recording.start_recording('Transfer retained cube1 leftward above clear table')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.285,-.09,.12],s['joints'],s['limits'],tilt=40,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],5,precision=True);print('precision',m['precision']);print('joints',m['state']['joints']);print('tip',m['state']['tip_xyz_m']);print('faults',m['state']['faults'])
recording.stop_recording(False,'Partial transfer; placement not complete, retain held object')