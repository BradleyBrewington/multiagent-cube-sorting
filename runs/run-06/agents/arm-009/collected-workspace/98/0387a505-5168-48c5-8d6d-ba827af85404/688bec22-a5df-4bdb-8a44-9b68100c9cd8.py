import robot_resources as r
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.18,-.30,.125],s['joints'],s['limits'],tilt=45,roll=0,offset=[0,-.025,0])
 print(r.move(b,p['joints'],9,precision=True))