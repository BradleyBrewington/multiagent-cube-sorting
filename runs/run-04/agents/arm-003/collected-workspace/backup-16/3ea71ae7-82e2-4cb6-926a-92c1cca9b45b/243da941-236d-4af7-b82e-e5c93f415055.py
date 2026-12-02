import robot_resources as r,recording,numpy as np,time
recording.start_recording('Transfer retained cube1 to leftmost station')
with r.hardware() as bus:
 for xyz in [[.18,.26,.16],[.20,.08,.16],[.245,-.08,.14]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist())
  m=r.move(bus,p['joints'],4,precision=True);print(m)
  if max(abs(m['requested'][j]-m['final'][j]) for j in m['requested'])>6:raise RuntimeError('tracking deviation stop')
 time.sleep(1)
print(recording.stop_recording(success=True,notes='Cube1 transported above clear leftmost placement slot'))