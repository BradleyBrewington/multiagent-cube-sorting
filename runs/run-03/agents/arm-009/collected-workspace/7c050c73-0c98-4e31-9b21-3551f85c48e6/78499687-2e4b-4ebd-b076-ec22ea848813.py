import robot_resources as r,recording
recording.start_recording('Clear cube1 upper-right edge with fixed finger')
with r.hardware() as bus:
 for xyz in [[.17,.23,.08],[.155,.255,.08],[.155,.255,.035]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Fixed finger outside upper-right edge before deeper descent')