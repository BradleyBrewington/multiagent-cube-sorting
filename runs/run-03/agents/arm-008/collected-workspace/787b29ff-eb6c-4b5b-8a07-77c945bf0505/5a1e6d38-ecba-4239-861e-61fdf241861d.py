import robot_resources as r,recording
print(recording.start_recording('Move cube 1 leftward for ascending cube ordering relay'))
with r.hardware() as b:
 s=r.state(b)
 p=r.cartesian_plan([.25,-.012,.12],s['joints'],s['limits'],tilt=30,roll=22,offset=[0,-.025,0])
 print(r.move(b,p['joints'],6,precision=True))
