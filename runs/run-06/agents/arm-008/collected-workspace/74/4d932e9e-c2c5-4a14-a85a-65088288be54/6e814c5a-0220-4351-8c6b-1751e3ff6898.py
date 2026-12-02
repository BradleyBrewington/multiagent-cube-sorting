import robot_resources as r,recording
print(recording.start_recording('Retract empty pusher and park after cube2 inner relay slide'))
with r.hardware() as b:
 for xyz in [[.275,-.30,.06],[.25,-.25,.14]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=65,roll=0);o=r.move(b,p['joints'],5,precision=True);print(o)
  if max(abs(o['requested'][k]-o['final'][k]) for k in o['requested'])>4:raise RuntimeError('tracking')
 print(r.move(b,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},7,precision=True))
 print(r.state(b)['faults'])
print(recording.stop_recording(success=True,notes='Cube2 moved deeper into009 receiver workspace; empty008parked. Overall sort remains pending final relay.'))