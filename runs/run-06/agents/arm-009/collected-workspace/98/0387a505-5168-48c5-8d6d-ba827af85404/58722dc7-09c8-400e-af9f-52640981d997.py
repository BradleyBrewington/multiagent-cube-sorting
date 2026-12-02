import robot_resources as r
with r.hardware() as b:
 for xyz,t,roll in [([.20,-.33,.13],50,0),([.27,-.003,.125],30,-25),([.27,-.003,.08],30,-25)]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=t,roll=roll,offset=[0,-.025,0]);print(r.move(b,p['joints'],7,precision=True))