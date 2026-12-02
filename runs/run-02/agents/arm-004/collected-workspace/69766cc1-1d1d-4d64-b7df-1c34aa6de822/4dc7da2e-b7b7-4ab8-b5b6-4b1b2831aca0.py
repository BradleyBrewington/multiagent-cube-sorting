import robot_resources as r,numpy as np,recording
recording.start_recording('Cube3 side engagement with slight radial retraction')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.208,-.270,.035],s['joints'],s['limits'],tilt=35,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],3,precision=True);print('precision',m['precision']);print('tip',m['state']['tip_xyz_m']);print('faults',m['state']['faults'])
recording.stop_recording(False,'Final grasp approach pending visual check')