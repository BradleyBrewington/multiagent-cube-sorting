import robot_resources as r,recording,numpy as np
recording.start_recording('Cautious cube3 approach descent')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.313,-.222,.045],s['joints'],s['limits'],tilt=50,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.030)
 print(r.move(bus,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Pregrasp only')