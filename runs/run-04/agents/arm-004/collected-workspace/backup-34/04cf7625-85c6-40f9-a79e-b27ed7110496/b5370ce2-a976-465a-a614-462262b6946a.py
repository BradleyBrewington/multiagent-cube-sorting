import robot_resources as r,recording,numpy as np
recording.start_recording('Short cube3 retained transport check')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.25,-.12,.085],s['joints'],s['limits'],tilt=30,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.040);print(r.move(bus,p['joints'],8,precision=True))
recording.stop_recording(success=False,notes='Short transport verification follows')