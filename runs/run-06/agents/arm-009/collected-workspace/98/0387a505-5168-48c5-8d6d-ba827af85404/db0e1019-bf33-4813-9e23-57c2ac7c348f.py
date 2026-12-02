import robot_resources as r
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.20,-.33,.075],s['joints'],s['limits'],tilt=50,roll=0,offset=[0,-.025,0]);print(p)
 print(r.move(b,p['joints'],5,precision=True))