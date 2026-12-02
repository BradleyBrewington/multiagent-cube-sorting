import robot_resources as r,recording
recording.start_recording('Relay cube4 across arm009')
with r.hardware() as bus:
 for xyz in [[.23,0,.17],[.20,.16,.16],[.18,.30,.14]]:
  s=r.state(bus);b=dict(s['limits']);b['elbow_flex']=[-85,98];p=r.cartesian_plan(xyz,s['joints'],b,tilt=45,roll=0,offset=[0,-.025,0]);m=r.move(bus,p['joints'],5,precision=True);print(xyz,m)
  if max(abs(m['final'][j]-m['requested'][j]) for j in m['requested'])>3: raise RuntimeError('Pause for tracking residual')
recording.stop_recording(success=False,notes='Cube4 carried to right handoff; lowering next')