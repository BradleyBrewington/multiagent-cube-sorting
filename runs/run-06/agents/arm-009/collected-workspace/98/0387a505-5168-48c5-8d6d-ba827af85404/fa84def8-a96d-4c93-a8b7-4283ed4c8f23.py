import robot_resources as r,recording
recording.start_recording('Receive cube2 and approach from arm009')
with r.hardware() as b:
 for xyz in [[.256,.238,.13],[.256,.238,.060]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],10,precision=True))
recording.stop_recording(success=False,notes='Visual approach before closure')