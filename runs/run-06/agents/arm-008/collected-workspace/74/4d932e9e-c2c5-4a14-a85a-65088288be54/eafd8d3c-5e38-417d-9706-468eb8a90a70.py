import robot_resources as r,recording
print(recording.start_recording('Cube2 visual fixed-fingertip alignment correction'))
with r.hardware() as b:
 for xyz in [[.331,-.159,.06],[.348,-.166,.06],[.348,-.166,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=40,roll=-75,offset=[0,-.03,0]);o=r.move(b,p['joints'],3,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
print(recording.stop_recording(success=False,notes='Corrected observed fixed tip from top-face center toward near outside edge.'))