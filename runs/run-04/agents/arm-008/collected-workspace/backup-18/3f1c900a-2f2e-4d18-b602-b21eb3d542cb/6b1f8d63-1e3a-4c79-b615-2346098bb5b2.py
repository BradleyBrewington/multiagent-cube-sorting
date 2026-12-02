import robot_resources as r,recording,json
print(recording.start_recording('Move cube 2 leftward to shared handoff for ascending left-to-right order'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.270,-.0244,.10],s['joints'],s['limits'],tilt=10,roll=28,offset=[0,-.024,0])
 print('PLAN',p)
 print(r.move(bus,p['joints'],6,precision=True))
 print('STATE',r.state(bus))