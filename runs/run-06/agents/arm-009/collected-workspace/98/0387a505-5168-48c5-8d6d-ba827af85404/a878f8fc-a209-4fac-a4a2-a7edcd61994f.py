import robot_resources as r,recording
recording.start_recording('Reposition fixed jaw outside current cube2 edge')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.272,.255,.10],s['joints'],s['limits'],tilt=45,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],5,precision=True))
 print(r.move(b,{'gripper':50},2))
 for xyz in [[.268,.285,.10],[.268,.285,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Fresh-edge approach pending camera')