import robot_resources as r,recording,math
recording.start_recording('Cube2 effort-regulated grasp and short retention lift')
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g)
 s=r.state(bus)
 if g['contact_hold'] is not None:
  roll=s['joints']['wrist_roll']
  for _ in range(4):
   p=r.solve([.1545,.2442,.06],[0,0,-1],s['joints'],s['limits'],roll=roll,offset=[0,-.032,0]);a=p['aperture_axis_base'];roll=(roll-math.degrees(math.atan2(a[1],a[0]))+180)%360-180
  p=r.cartesian_plan([.1545,.2442,.06],s['joints'],s['limits'],axis=[0,0,-1],roll=roll,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Short lift awaiting visual retention verification')