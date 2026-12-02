import robot_resources as r,recording
print(recording.start_recording('Recover slipped cube2, reapproach with aligned full-width jaws'))
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 for xyz,tilt,roll in [([.18,-.25,.14],50,0),([.287,-.168,.12],45,25),([.297,-.168,.065],45,25)]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=[0,-.027,0]);o=r.move(b,p['joints'],4,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking discrepancy')
print(recording.stop_recording(success=False,notes='Prior carry slipped cube onto table; recovery pregrasp reached for inspection.'))