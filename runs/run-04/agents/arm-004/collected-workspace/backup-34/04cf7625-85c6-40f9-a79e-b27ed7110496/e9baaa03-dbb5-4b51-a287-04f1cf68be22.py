import robot_resources as r,recording,numpy as np
recording.start_recording('Cube2 cautious descend to top-face clearance')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.081,.361,.06],s['joints'],s['limits'],tilt=40,roll=0,offset=np.array([-.229174399,.973385378,0])*.032);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Visual alignment before side grasp')