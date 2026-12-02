import robot_resources as r,recording
recording.start_recording('Recover cube2 with angled grasp and short lift')
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g['contact_hold'],g['state']['joints']['gripper']);assert g['contact_hold'] is not None
 s=r.state(bus);p=r.cartesian_plan([.25,-.335,.055],s['joints'],s['limits'],tilt=45,roll=177.2,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Recovery lift pending camera check')