import robot_resources as r,recording,numpy as np
recording.start_recording('Short low inward cube2 transfer with current corner contact')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.094,.348,.055],s['joints'],s['limits'],tilt=50,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.032);print(r.move(bus,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Short low transfer; inspect contact and table seam')