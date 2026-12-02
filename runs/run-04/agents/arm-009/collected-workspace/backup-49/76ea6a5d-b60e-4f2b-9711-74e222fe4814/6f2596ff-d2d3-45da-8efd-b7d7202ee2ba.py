import robot_resources as r,recording
recording.start_recording('Cube2 extended reach pickup for final gap correction')
with r.hardware() as bus:
 for xyz in [[.12,-.35,.10],[.12,-.35,.028]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=50,roll=170,offset=[0,-.032,0]);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Await visual alignment before closing on2')