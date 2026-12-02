import robot_resources as r,recording,numpy as np
recording.start_recording('Grasp cube1 at side faces and lift for visual retention check')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.250,.048,.028],s['joints'],s['limits'],tilt=30,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.022)
 print(r.move(bus,p['joints'],4,precision=True))
 print(r.grip(bus))
 s=r.state(bus);p=r.cartesian_plan([.250,.048,.10],s['joints'],s['limits'],tilt=30,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.022)
 print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Lift attempted; retention verification follows')