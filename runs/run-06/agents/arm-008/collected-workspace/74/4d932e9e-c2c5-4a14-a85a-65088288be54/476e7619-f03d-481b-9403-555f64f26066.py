import robot_resources as r,recording
print(recording.start_recording('Cube2 controlled tabletop reposition approach'))
with r.hardware() as b:
 print(r.move(b,{'gripper':0},2))
 for xyz in [[.29,-.18,.15],[.36,-.13,.09],[.36,-.13,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=55,roll=0);o=r.move(b,p['joints'],4,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
print(recording.stop_recording(success=False,notes='Closed empty tip placed outside front-right cube face for short observed slide.'))