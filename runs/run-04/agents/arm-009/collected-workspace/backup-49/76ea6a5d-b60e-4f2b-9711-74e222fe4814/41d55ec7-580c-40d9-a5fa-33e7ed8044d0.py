import robot_resources as r,recording
recording.start_recording('Recover cube2 rearward in short low steps')
with r.hardware() as bus:
 g=r.grip(bus);opening=g['state']['joints']['gripper'];print('refresh',g['contact_hold'],opening);assert g['contact_hold'] is not None
 for xyz in [[.23,-.325,.06],[.205,-.315,.06],[.18,-.315,.06],[.155,-.325,.06]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=177.2,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True));s=r.state(bus);print(s['joints']['gripper']);assert abs(s['joints']['gripper']-opening)<2
recording.stop_recording(success=False,notes='Rearward recovery before final extension')