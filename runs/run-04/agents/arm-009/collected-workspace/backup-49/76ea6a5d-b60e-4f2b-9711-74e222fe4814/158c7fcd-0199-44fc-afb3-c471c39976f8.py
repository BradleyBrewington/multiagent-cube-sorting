import robot_resources as r,recording,math
recording.start_recording('Cube2 deeper regrasp and lift')
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g['contact_hold'],g['state']['joints']['gripper']);assert g['contact_hold'] is not None
 s=r.state(bus);p=r.cartesian_plan([.141,.243,.055],s['joints'],s['limits'],axis=[0,0,-1],roll=21.286,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Regrasp lift pending retention check')