import robot_resources as r,recording
recording.start_recording('Replanned extended cube1 handoff')
with r.hardware() as bus:
 for xyz,tilt in [([.15,-.33,.11],50),([.14,-.38,.10],50),([.14,-.38,.06],50)]:
  s=r.state(bus);b=dict(s['limits']);b['elbow_flex']=[-85,b['elbow_flex'][1]];p=r.cartesian_plan(xyz,s['joints'],b,tilt=tilt,roll=0,offset=[0,-.025,0]);m=r.move(bus,p['joints'],5,precision=True);print(xyz,m)
  if max(abs(m['final'][j]-m['requested'][j]) for j in m['requested'])>3: raise RuntimeError('Tracking stop')
recording.stop_recording(success=False,notes='Extended placement staged')