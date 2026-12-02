import robot_resources as r,recording
recording.start_recording('Extend cube1 relay farther left for recipient reach')
with r.hardware() as bus:
 for xyz,tilt in [([.17,-.28,.13],30),([.15,-.32,.12],40),([.14,-.38,.10],50),([.14,-.38,.06],50)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=0,offset=[0,-.025,0]);m=r.move(bus,p['joints'],4,precision=True);print(xyz,m)
  if max(abs(m['final'][j]-m['requested'][j]) for j in m['requested'])>3: raise RuntimeError('Tracking stop')
recording.stop_recording(success=False,notes='Extended handoff lowered; visual table check next')