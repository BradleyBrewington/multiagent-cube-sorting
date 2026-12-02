import robot_resources as r,recording,numpy as np
recording.start_recording('Empty gripper retreat70mm above staged cube3')
with r.hardware() as bus:
 s=r.state(bus);p=np.array(s['tip_xyz_m']);p[2]+=.07
 a=r.solve(p,s['tip_axis_base'],s['joints'],s['limits']);assert a['usable_kinematically']
 m=r.move(bus,a['joints'],4,precision=True);print(m['precision'])
recording.stop_recording(False,'Empty retreat; no new grasp')