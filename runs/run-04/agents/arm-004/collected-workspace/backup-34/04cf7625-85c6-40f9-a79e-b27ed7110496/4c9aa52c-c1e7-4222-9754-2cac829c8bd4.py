import robot_resources as r,recording,numpy as np
recording.start_recording('Cube1 cautious descent above grasp')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.246,.048,.055],s['joints'],s['limits'],tilt=30,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.022)
 print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Approach only; visual check before grasp')