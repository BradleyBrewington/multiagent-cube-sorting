import robot_resources as r,recording,numpy as np
recording.start_recording('Cube2 aligned descent with fresh measured start')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.094,.378,.055],s['joints'],s['limits'],tilt=50,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.032);print(r.move(bus,p['joints'],5,precision=True));s=r.state(bus);print('tip',s['tip_xyz_m'])
recording.stop_recording(success=False,notes='Inspect before lower grasp')