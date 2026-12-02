import robot_resources as r,recording
print(recording.start_recording('Cube2 remeasured opposite-radial pregrasp preserving measured roll'))
with r.hardware() as b:
 for xyz in [[.331,-.159,.075],[.331,-.159,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=40,roll=-75,offset=[0,-.03,0]);o=r.move(b,p['joints'],4,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
print(recording.stop_recording(success=False,notes='Pregrasp with roll -75 avoiding prior tracking excursion.'))