import robot_resources as r,recording,math
recording.start_recording('Cube2 regrasp with measured image alignment correction')
with r.hardware() as bus:
 for xyz in [[.141,.243,.065],[.141,.243,.024]]:
  s=r.state(bus);roll=s['joints']['wrist_roll']
  for _ in range(4):
   p=r.solve(xyz,[0,0,-1],s['joints'],s['limits'],roll=roll,offset=[0,-.032,0]);a=p['aperture_axis_base'];roll=(roll-math.degrees(math.atan2(a[1],a[0]))+180)%360-180
  p=r.cartesian_plan(xyz,s['joints'],s['limits'],axis=[0,0,-1],roll=roll,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Aligned descent awaiting visual confirmation before closure')