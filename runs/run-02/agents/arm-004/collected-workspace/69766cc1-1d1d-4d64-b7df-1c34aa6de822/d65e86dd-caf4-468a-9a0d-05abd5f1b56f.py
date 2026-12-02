import robot_resources as r,numpy as np,recording
recording.start_recording('Cube3 high lift before seam transfer')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.27,.12,.14],s['joints'],s['limits'],tilt=50,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],5,precision=True)
 print('precision',m['precision']);print('tip',m['state']['tip_xyz_m']);print('gripper',m['state']['joints']['gripper']);print('faults',m['state']['faults'])
recording.stop_recording(False,'High lift pending camera verdict')