import robot_resources as r, recording
print(recording.start_recording('Reapproach cube2 from right for controlled tabletop slide to relay interior'))
with r.hardware() as b:
 print(r.move(b,{'gripper':0},2,precision=True))
 for xyz in [[.18,-.055,.12],[.18,-.055,.025]]:
  s=r.state(b); p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=55,roll=0)
  o=r.move(b,p['joints'],4,precision=True); print(o)
  if max(abs(o['requested'][k]-o['final'][k]) for k in o['requested'])>4: raise RuntimeError('Tracking stop')
print(recording.stop_recording(success=False,notes='Approach only; inspect pusher before contact'))