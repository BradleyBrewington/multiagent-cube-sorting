import robot_resources as r,recording
print(recording.start_recording('Carry retained cube2 to verified left relay hover'))
with r.hardware() as b:
 for xyz,tilt,roll in [([.22,-.18,.12],40,-10),([.18,-.28,.12],50,0),([.18,-.33,.10],50,0)]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=[0,-.027,0]);o=r.move(b,p['joints'],5,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking discrepancy')
print(recording.stop_recording(success=True,notes='Carried cube2 after verified retained lift; held at receiver hover pending visual check.'))