import robot_resources as r,recording
recording.start_recording('Relay cube1 across arm009 at safe height')
with r.hardware() as bus:
 for xyz in [[.20,.16,.15],[.23,0,.16],[.20,-.16,.15],[.17,-.28,.13]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);m=r.move(bus,p['joints'],4,precision=True);print(xyz,m)
  if max(abs(m['final'][j]-m['requested'][j]) for j in m['requested'])>3: raise RuntimeError('Tracking residual above 3deg; stop for inspection')
recording.stop_recording(success=False,notes='Held cube1 above left handoff; placement next')