import robot_resources as r,numpy as np,recording
recording.start_recording('Reacquire cube3 for alternate sorted handoff')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.275,.12,.12],s['joints'],s['limits'],tilt=45,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],10,precision=True)
 print('precision',m['precision']);print('tip',m['state']['tip_xyz_m']);print('faults',m['state']['faults'])
recording.stop_recording(False,'High approach only')