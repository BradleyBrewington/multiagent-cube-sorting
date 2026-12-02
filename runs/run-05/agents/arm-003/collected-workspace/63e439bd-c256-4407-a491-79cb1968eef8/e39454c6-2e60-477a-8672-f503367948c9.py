import robot_resources as r, recording, numpy as np, json
print(recording.start_recording('Move cube 3 from left to right after cube 2'))
with r.hardware() as bus:
 s=r.state(bus)
 o=np.array([.8827607898283312,.4698227196950578,0])*.030
 p=r.cartesian_plan([.292135,-.066266,.12],s['joints'],s['limits'],tilt=20,roll=-44,offset=o)
 print('plan',p)
 print('move',r.move(bus,p['joints'],6,precision=True))
 print('state',r.state(bus))