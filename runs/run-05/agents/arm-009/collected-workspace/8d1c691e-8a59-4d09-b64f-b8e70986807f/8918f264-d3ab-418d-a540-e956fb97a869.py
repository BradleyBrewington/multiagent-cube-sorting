import robot_resources as r, recording, json
print(recording.start_recording(task='Move cube 1 rightward first in numbered sequence'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.270,-.079,.12],s['joints'],s['limits'],tilt=30,roll=60,offset=[0,-.026,0])
 print('plan',p)
 print(r.move(bus,p['joints'],4,precision=True))