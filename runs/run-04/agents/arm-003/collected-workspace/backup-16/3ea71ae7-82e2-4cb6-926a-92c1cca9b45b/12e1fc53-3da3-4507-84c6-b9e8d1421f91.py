import robot_resources as r,recording,numpy as np,time
recording.start_recording('Transport cube3 to rightward handoff')
with r.hardware() as bus:
 for xyz,tilt,roll in [([.2363,-.0044,.14],25,12),([.20,.10,.16],35,-45),([.18,.27,.12],35,-45)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=(np.array([.88276,.46982,0])*.032).tolist())
  m=r.move(bus,p['joints'],5,precision=True);print(m)
  if max(abs(m['requested'][j]-m['final'][j]) for j in m['requested'])>6:raise RuntimeError('tracking deviation stop')
 time.sleep(1)
print(recording.stop_recording(success=True,notes='Retained cube3 transported above handoff location'))