import robot_resources as r,recording,json
print(recording.start_recording('Cube2 handoff complete, retract empty arm and park'))
with r.hardware() as b:
 for xyz in [[.235,-.205,.055],[.235,-.205,.14]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=55,roll=0);o=r.move(b,p['joints'],4,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
 cfg=json.load(open('capabilities.json'));q=cfg['parking_joints_deg'];q['gripper']=cfg['parking_gripper_percent'];print(r.move(b,q,7,precision=True));print(r.state(b))
print(recording.stop_recording(success=True,notes='Cube2 slid safely to arm009 receiver-confirmed zone; empty arm parked. Global sort still pending009/004 relay.'))