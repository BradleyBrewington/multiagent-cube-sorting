import robot_resources as r,recording,numpy as np,time
recording.start_recording('Approach cube3 for rightward relay')
with r.hardware() as bus:
 for z in [.14,.08,.038]:
  s=r.state(bus);p=r.cartesian_plan([.246,.043,z],s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist())
  m=r.move(bus,p['joints'],4,precision=True);print(m)
  if max(abs(m['requested'][j]-m['final'][j]) for j in m['requested'])>6:raise RuntimeError('tracking deviation stop')
 time.sleep(1)
print(recording.stop_recording(success=True,notes='Pregrasp cube3 reached; visual check before closing'))