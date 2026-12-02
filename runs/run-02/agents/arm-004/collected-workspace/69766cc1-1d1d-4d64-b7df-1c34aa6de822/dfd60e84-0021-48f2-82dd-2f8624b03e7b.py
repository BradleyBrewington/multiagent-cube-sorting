import robot_resources as r,numpy as np,recording
recording.start_recording('Safely retract retained cube3 from unverified seam transfer')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.18,.28,.14],s['joints'],s['limits'],tilt=60,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],6,precision=True)
 print('precision',m['precision']);print('tip',m['state']['tip_xyz_m']);print('gripper',m['state']['joints']['gripper']);print('faults',m['state']['faults'])
recording.stop_recording(False,'Cross-seam placement aborted; cube retained during staged retraction')