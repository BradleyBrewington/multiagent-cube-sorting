import robot_resources as r,recording,numpy as np
recording.start_recording('Visually corrected cube3 side clearance and grasp')
o=np.array([-.229174399,.973385378,0])*.040
with r.hardware() as bus:
 for xyz in [[.252,-.236,.055],[.252,-.236,.028]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=16.25,offset=o);print(r.move(bus,p['joints'],4,precision=True))
 g=r.grip(bus);print(g['feedback']);print(g['state']['joints'])
 s=r.state(bus);p=r.cartesian_plan([.252,-.236,.085],s['joints'],s['limits'],tilt=30,roll=16.25,offset=o);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Retention check follows revised side clearance')