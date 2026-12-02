import robot_resources as r,recording,math
recording.start_recording('Cube2 world-aperture-preserving short transport')
with r.hardware() as bus:
 for xyz in [[.147,.227,.06],[.14,.21,.06]]:
  s=r.state(bus);roll=s['joints']['wrist_roll']
  for _ in range(4):
   p=r.solve(xyz,[0,0,-1],s['joints'],s['limits'],roll=roll,offset=[0,-.032,0]);a=p['aperture_axis_base'];roll=(roll-math.degrees(math.atan2(a[1],a[0]))+180)%360-180
  p=r.cartesian_plan(xyz,s['joints'],s['limits'],axis=[0,0,-1],roll=roll,offset=[0,-.032,0]);o=r.move(bus,p['joints'],3,precision=True);print(xyz,o)
  assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<4
 print('gripper',r.state(bus)['joints']['gripper'])
recording.stop_recording(success=False,notes='Short transport awaiting visual check')