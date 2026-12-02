import robot_resources as r,recording,numpy as np
recording.start_recording('Deeper cube2 side grasp at fresh position')
o=np.array([-.229174399,.973385378,0])*.032
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.135,.375,.035],s['joints'],s['limits'],tilt=60,roll=16.25,offset=o);print(r.move(bus,p['joints'],4,precision=True));print('tip',r.state(bus)['tip_xyz_m'])
 g=r.grip(bus);print(g['feedback']);print(g['state']['joints'])
recording.stop_recording(success=False,notes='Grasp inspection before short lift')