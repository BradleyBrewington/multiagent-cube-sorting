import robot_resources as r, recording, json
print(recording.start_recording('Sort cube 2 via left relay to arm009, inspect empty handoff first'))
with r.hardware() as b:
 s=r.state(b)
 for xyz in [[.18,-.23,.14],[.18,-.33,.075]]:
  s=r.state(b); p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=50,roll=0,offset=[0,-.027,0])
  print('plan',xyz,p['minimum_interpolated_tip_z_m']); out=r.move(b,p['joints'],5,precision=True); print(out)
  if max(abs(out['requested'][j]-out['final'][j]) for j in out['requested'])>4: raise RuntimeError('Tracking discrepancy; stop for observation')
 print(r.state(b))