import robot_resources as r,numpy as np,recording
recording.start_recording('Cube1 final bounded grasp approach')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.306,.003,.03],s['joints'],s['limits'],tilt=30,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],3,precision=True);print('precision',m['precision']);print('joints',m['state']['joints']);print('tip',m['state']['tip_xyz_m']);print('faults',m['state']['faults'])
recording.stop_recording(True,'Approach only, no grip commanded; bounded20mm descent.')