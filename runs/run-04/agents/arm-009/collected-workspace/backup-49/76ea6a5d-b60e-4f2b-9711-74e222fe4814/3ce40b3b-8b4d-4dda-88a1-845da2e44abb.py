import robot_resources as r,recording
recording.start_recording('Recover forward-shifted cube2; use level aperture and high release later')
with r.hardware() as bus:
 for xyz in [[.25,-.335,.10],[.25,-.335,.032]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=177.2,offset=[0,-.032,0]);print(p['aperture_axis_base']);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Recovery alignment requires visual check')