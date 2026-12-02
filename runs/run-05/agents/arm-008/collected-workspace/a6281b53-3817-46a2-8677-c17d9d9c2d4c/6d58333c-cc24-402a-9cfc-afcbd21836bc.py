import robot_resources as r,recording,json
print(recording.start_recording('Move numbered cube 2 rightward after cube 1, then park'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.275,-.054,.12],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0])
 print('plan',p)
 print('move',r.move(bus,p['joints'],5,precision=True))
 print('state',r.state(bus))