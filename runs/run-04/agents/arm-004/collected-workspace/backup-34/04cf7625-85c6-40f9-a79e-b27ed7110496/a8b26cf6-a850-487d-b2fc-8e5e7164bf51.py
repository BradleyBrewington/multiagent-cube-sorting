import robot_resources as r,recording,numpy as np
recording.start_recording('Second short inward cube2 transfer')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.094,.318,.065],s['joints'],s['limits'],tilt=50,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.032);print(r.move(bus,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Check low cube2 retention before next segment')