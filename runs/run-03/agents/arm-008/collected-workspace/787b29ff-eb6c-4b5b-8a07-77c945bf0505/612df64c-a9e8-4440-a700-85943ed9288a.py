import robot_resources as r,recording
recording.start_recording('Cube4 raised jaw alignment outside top footprint')
with r.hardware() as b:
 for pt in [[.162,-.188,.11],[.175,-.176,.11],[.175,-.176,.055]]:
  s=r.state(b);p=r.cartesian_plan(pt,s['joints'],s['limits'],tilt=35,roll=3,offset=[0,-.025,0]);print(r.move(b,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Moved fixed jaw outside cube top before deeper descent')