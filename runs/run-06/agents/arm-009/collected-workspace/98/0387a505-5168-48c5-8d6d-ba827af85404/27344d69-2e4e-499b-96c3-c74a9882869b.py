import robot_resources as r,recording
recording.start_recording('Move front pusher to bring cube2 into inner vertical grasp zone')
with r.hardware() as b:
 print(r.move(b,{'gripper':0},3))
 for xyz in [[.35,.15,.12],[.35,.15,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=60,roll=0);print(r.move(b,p['joints'],9,precision=True))
recording.stop_recording(success=False,notes='Closed tip outside front face, observe before pushing')