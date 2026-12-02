import robot_resources as r,recording,math
recording.start_recording('Cube2 rear-row transport past arm center')
with r.hardware() as bus:
 for y in [.065,.035,.005,-.025,-.055,-.085]:
  s=r.state(bus);roll=s['joints']['wrist_roll'];xyz=[.14,y,.055]
  for _ in range(5):
   p=r.solve(xyz,[0,0,-1],s['joints'],s['limits'],roll=roll,offset=[0,-.032,0]);a=p['aperture_axis_base'];roll=(roll-math.degrees(math.atan2(a[1],a[0]))+180)%360-180
  p=r.cartesian_plan(xyz,s['joints'],s['limits'],axis=[0,0,-1],roll=roll,offset=[0,-.032,0]);o=r.move(bus,p['joints'],3,precision=True);print(y,o)
  s=r.state(bus);print('gripper',s['joints']['gripper']);assert s['joints']['gripper']>29
  assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<4
recording.stop_recording(success=False,notes='Transport continuing; verify retained cube visually')