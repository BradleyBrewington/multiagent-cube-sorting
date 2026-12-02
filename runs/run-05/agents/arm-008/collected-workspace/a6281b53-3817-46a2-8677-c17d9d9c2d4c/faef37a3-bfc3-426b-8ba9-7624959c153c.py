import robot_resources as r,recording
print(recording.start_recording('Cube 2 adaptive closure and short test lift'))
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g)
 if g['feedback'].get('outcome') not in ['fault']:
  s=r.state(bus);T=r.tool_pose(s['joints']);point=T[:3,3]+T[:3,:3]@[0,-.025,0];point[2]+=.035
  p=r.cartesian_plan(point,s['joints'],s['limits'],axis=T[:3,2],roll=s['joints']['wrist_roll'],offset=[0,-.025,0]);print('lift',r.move(bus,p['joints'],3,precision=True))
print(recording.stop_recording(success=False,notes='Short test lift; requires camera retention verification'))