import robot_resources as r,recording
recording.start_recording('Deeper cube2 side grasp visual approach')
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 for xyz in [[.255,.238,.12],[.272,.255,.030]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],7,precision=True))
 print(r.move(b,{'gripper':30},2))
recording.stop_recording(success=False,notes='Partial closure inspect')