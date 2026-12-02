import robot_resources as r,recording
recording.start_recording('Cube2 low extended handoff with no downward table compression')
with r.hardware() as bus:
 g=r.grip(bus);opening=g['state']['joints']['gripper'];print('refresh',opening);assert g['contact_hold'] is not None
 for xyz in [[.13,-.345,.06],[.105,-.365,.06],[.085,-.385,.055]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=177.2,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True));now=r.state(bus)['joints']['gripper'];print('opening',now);assert abs(now-opening)<2
recording.stop_recording(success=False,notes='Cube2 above final handoff, visual check before releasing at current height')