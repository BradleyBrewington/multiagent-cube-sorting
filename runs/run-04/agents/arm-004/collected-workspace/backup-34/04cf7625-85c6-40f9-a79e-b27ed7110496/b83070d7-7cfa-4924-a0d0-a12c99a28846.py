import robot_resources as r,recording,numpy as np
recording.start_recording('Grasp cube3 and short lift')
o=np.array([-.229174399,.973385378,0])*.030
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.313,-.222,.028],s['joints'],s['limits'],tilt=50,roll=16.25,offset=o);print(r.move(bus,p['joints'],3,precision=True))
 g=r.grip(bus);print(g['feedback']);print(g['state']['joints'])
 s=r.state(bus);p=r.cartesian_plan([.313,-.222,.08],s['joints'],s['limits'],tilt=50,roll=16.25,offset=o);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Short lift; visual retention check follows')