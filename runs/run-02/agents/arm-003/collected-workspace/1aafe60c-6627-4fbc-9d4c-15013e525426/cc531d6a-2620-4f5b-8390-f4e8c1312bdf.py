import robot_resources as r,recording,numpy as np
recording.start_recording('Cube3 third grasp tilt30 and10mm retention test')
with r.hardware() as bus:
 g=r.grip(bus);print(g['feedback']);assert g['feedback']['control_completed']
 s=r.state(bus);p=np.array(s['tip_xyz_m']);p[2]+=.010
 a=r.solve(p,s['tip_axis_base'],s['joints'],s['limits']);assert a['usable_kinematically']
 m=r.move(bus,a['joints'],2,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'10mm test complete pending camera retention verdict')