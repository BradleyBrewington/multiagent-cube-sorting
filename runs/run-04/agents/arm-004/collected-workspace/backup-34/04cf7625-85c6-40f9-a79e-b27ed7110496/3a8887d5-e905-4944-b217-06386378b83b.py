import robot_resources as r,recording,numpy as np
recording.start_recording('Reapproach cube2 fresh position after corner slipped')
o=np.array([-.229174399,.973385378,0])*.032
with r.hardware() as bus:
 print(r.move(bus,{'gripper':60},2))
 for xyz in [[.135,.375,.12],[.135,.375,.07]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=60,roll=16.25,offset=o);print(r.move(bus,p['joints'],6,precision=True));print(r.state(bus)['tip_xyz_m'])
recording.stop_recording(success=False,notes='Reobserved cube position approached; inspect before closure')