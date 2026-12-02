import robot_resources as r,numpy as np,recording
recording.start_recording('Retract unloaded arm to shorter high clearance pose')
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.055,.34,.15],s['joints'],s['limits'],tilt=65,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],6,precision=True)
 print('precision',m['precision']);print('tip',m['state']['tip_xyz_m']);print('faults',m['state']['faults'])
recording.stop_recording(False,'Empty recovery retreat')