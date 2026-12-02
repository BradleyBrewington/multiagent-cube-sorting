import robot_resources as r,recording,math
recording.start_recording('Cube2 adaptive hold refresh and short carry')
with r.hardware() as bus:
 g=r.grip(bus);print('hold',g['state']['joints']['gripper'],g['contact_hold']);assert g['contact_hold'] is not None
 s=r.state(bus);roll=s['joints']['wrist_roll'];xyz=[.14,.215,.055]
 for _ in range(4):
  p=r.solve(xyz,[0,0,-1],s['joints'],s['limits'],roll=roll,offset=[0,-.032,0]);a=p['aperture_axis_base'];roll=(roll-math.degrees(math.atan2(a[1],a[0]))+180)%360-180
 p=r.cartesian_plan(xyz,s['joints'],s['limits'],axis=[0,0,-1],roll=roll,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True));print('gripper',r.state(bus)['joints']['gripper'])
recording.stop_recording(success=False,notes='Short carry requires visual retention check')