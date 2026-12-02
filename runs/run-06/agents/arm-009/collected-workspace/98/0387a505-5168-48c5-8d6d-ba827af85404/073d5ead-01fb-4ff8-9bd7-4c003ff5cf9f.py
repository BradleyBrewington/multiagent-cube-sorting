import robot_resources as r,recording
recording.start_recording('Visually corrected cube1 approach')
with r.hardware() as b:
 for xyz in [[.268,.031,.12],[.268,.031,.055]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=-15,offset=[0,-.027,0]); print(r.move(b,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Visual approach only')