import robot_resources as r,numpy as np,recording
recording.start_recording('Receive cube3 from left handoff: high approach')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.236,-.258,.12],s['joints'],s['limits'],tilt=50,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],8,precision=True);print('precision',m['precision']);print('tip',m['state']['tip_xyz_m']);print('joints',m['state']['joints']);print('faults',m['state']['faults'])
recording.stop_recording(False,'Approach segment only, grasp pending')