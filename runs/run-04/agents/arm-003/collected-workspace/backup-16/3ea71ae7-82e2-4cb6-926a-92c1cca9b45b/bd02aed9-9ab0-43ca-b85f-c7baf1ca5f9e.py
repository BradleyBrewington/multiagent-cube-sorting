import robot_resources as r, recording, numpy as np
recording.start_recording('Cube1 final descent and effort-regulated grasp')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.185,.305,.038],s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist())
 print(r.move(bus,p['joints'],4,precision=True));print('tip',r.state(bus)['tip_xyz_m'])
print(recording.stop_recording(success=True,notes='Descent waypoint reached; pending visual pregrasp check'))