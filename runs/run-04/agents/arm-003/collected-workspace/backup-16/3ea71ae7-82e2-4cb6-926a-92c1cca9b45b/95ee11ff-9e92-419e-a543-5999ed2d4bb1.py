import robot_resources as r, recording, numpy as np
print(recording.start_recording('Sort numbered cubes left to right: receive cube1 into leftmost station then relay cube3 right'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.185,.305,.12],s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist())
 print(r.move(bus,p['joints'],6,precision=True))
 print(r.state(bus))