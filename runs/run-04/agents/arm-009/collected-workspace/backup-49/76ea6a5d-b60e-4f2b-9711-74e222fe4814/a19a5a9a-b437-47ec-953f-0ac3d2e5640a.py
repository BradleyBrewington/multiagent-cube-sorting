import robot_resources as r,recording
recording.start_recording('Cube2 final35mm extended handoff correction')
with r.hardware() as bus:
 g=r.grip(bus);opening=g['state']['joints']['gripper'];print('refresh',g['contact_hold'],opening);assert g['contact_hold'] is not None
 for xyz in [[.11,-.368,.055],[.10,-.385,.055]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=50,roll=170,offset=[0,-.032,0]);o=r.move(bus,p['joints'],4,precision=True);print(o)
  s=r.state(bus);print('opening',s['joints']['gripper']);assert abs(s['joints']['gripper']-opening)<2
recording.stop_recording(success=False,notes='At last corrected handoff before placement')