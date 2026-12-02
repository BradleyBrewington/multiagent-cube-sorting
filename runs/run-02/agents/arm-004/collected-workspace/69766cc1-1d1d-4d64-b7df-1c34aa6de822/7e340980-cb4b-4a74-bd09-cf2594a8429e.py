import robot_resources as r,recording,json,numpy as np
print(recording.start_recording('Move cube1 leftward to clear spatial sorting route'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.306,.003,.12],s['joints'],s['limits'],tilt=30,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 print('plan',p)
 print('move',r.move(bus,p['joints'],6,precision=True))