import robot_resources as r,recording,numpy as np
recording.start_recording('Side-aligned cube3 grasp and retention test')
o=np.array([-.229174399,.973385378,0])*.025
with r.hardware() as bus:
 for xyz in [[.287,-.239,.045],[.287,-.239,.025]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=40,roll=65,offset=o);print(r.move(bus,p['joints'],3,precision=True))
 g=r.grip(bus);print(g['feedback']);print(g['state']['joints'])
 s=r.state(bus);p=r.cartesian_plan([.287,-.239,.08],s['joints'],s['limits'],tilt=40,roll=65,offset=o);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Retention requires current camera')