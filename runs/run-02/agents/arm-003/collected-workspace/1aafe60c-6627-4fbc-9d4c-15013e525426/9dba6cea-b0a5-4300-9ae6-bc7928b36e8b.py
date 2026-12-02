import robot_resources as r,recording,numpy as np
recording.start_recording('Empty gripper clear after second failed grasp')
with r.hardware() as bus:
 r.move(bus,{'gripper':60},2,precision=True)
 s=r.state(bus);p=np.array(s['tip_xyz_m']);p[2]=.13
 a=r.solve(p,s['tip_axis_base'],s['joints'],s['limits']);assert a['usable_kinematically'];m=r.move(bus,a['joints'],3,precision=True);print(m['precision'])
recording.stop_recording(False,'Recovery only')