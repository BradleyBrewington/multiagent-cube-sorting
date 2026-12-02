import robot_resources as r,numpy as np,recording
recording.start_recording('Cube1 visually checked incremental approach')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.306,.003,.05],s['joints'],s['limits'],tilt=30,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],3,precision=True);print('precision',m['precision']);print('state',m['state'])
recording.stop_recording(True,'Incremental approach only; no grasp yet. Precision and faults checked in output.')