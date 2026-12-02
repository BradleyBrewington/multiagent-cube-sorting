import robot_resources as r,recording
recording.start_recording('Cube2 tilted pickup with short retention lift')
with r.hardware() as bus:
 g=r.grip(bus);print('hold',g['contact_hold'],g['state']['joints']['gripper']);assert g['contact_hold'] is not None
 s=r.state(bus);p=r.cartesian_plan([.14,-.25,.06],s['joints'],s['limits'],tilt=35,roll=170,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Short lift pending retention confirmation')