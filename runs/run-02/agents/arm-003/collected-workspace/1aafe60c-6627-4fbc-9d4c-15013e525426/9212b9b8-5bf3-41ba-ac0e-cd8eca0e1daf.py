import robot_resources as r,recording,numpy as np
recording.start_recording('Cube3 lift60mm to test retention')
with r.hardware() as bus:
 s=r.state(bus);p=np.array(s['tip_xyz_m']);p[2]+=.06
 a=r.solve(p,s['tip_axis_base'],s['joints'],s['limits']);assert a['usable_kinematically']
 m=r.move(bus,a['joints'],3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Lift completed; visual retention assessment follows')