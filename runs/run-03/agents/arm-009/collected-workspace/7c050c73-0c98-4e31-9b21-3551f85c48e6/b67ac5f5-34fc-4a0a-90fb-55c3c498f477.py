import robot_resources as r,recording
recording.start_recording('Cube1 substantial clearance realignment')
with r.hardware() as bus:
 for xyz in [[.155,.255,.14],[.125,.258,.14],[.125,.258,.065]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Repositioned with high clearance for visual verification')