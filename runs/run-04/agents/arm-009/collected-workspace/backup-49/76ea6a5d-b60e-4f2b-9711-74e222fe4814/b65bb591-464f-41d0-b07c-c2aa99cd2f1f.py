import robot_resources as r, recording, math, json
print(recording.start_recording('Relay cube 2 from right handoff to left rear; leave cube 4 untouched'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.1545,.2442,.10],s['joints'],s['limits'],tilt=20,roll=25,offset=[0,-.032,0])
 print('plan',p)
 out=r.move(bus,p['joints'],5,precision=True);print(out)
 assert max(abs(out['requested'][j]-out['final'][j]) for j in out['requested'])<4
 print('state',r.state(bus))