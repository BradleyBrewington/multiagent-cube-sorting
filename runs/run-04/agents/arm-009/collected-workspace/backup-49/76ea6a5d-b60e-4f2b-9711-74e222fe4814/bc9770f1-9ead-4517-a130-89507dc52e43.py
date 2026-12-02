import robot_resources as r,recording,math
recording.start_recording('Cube2 vertical alignment above grasp')
with r.hardware() as bus:
 s=r.state(bus);roll=25
 for _ in range(4):
  p=r.solve([.1545,.2442,.065],[0,0,-1],s['joints'],s['limits'],roll=roll,offset=[0,-.032,0]);a=p['aperture_axis_base'];roll=(roll-math.degrees(math.atan2(a[1],a[0]))+180)%360-180
 assert p['usable_kinematically'],p
 p=r.cartesian_plan([.1545,.2442,.065],s['joints'],s['limits'],axis=[0,0,-1],roll=roll,offset=[0,-.032,0]);print(p)
 print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Alignment segment only; no grasp yet')