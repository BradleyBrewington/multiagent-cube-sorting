import robot_resources as r,recording
recording.start_recording('Cube2 low short transfer across station gap')
with r.hardware() as bus:
 g=r.grip(bus);opening=g['state']['joints']['gripper'];print('refresh',g['contact_hold'],opening);assert g['contact_hold'] is not None
 for xyz in [[.135,-.275,.06],[.13,-.30,.06],[.125,-.325,.06],[.12,-.35,.06]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=35,roll=170,offset=[0,-.032,0]);o=r.move(bus,p['joints'],4,precision=True);print(xyz,o)
  s=r.state(bus);print('opening',s['joints']['gripper']);assert abs(s['joints']['gripper']-opening)<2
  assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<4
recording.stop_recording(success=False,notes='At extended handoff above tabletop; check retention and place')