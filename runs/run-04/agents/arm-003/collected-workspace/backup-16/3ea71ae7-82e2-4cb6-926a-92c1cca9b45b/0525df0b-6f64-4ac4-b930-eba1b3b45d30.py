import robot_resources as r,recording,numpy as np,time
recording.start_recording('Re-align vertical grasp on shifted cube3')
with r.hardware() as bus:
 for z,tilt in [[.12,25],[.07,0],[.028,0]]:
  s=r.state(bus);p=r.cartesian_plan([.2363,-.0044,z],s['joints'],s['limits'],tilt=tilt,roll=12,offset=(np.array([.88276,.46982,0])*.032).tolist())
  m=r.move(bus,p['joints'],4,precision=True);print(m)
  if max(abs(m['requested'][j]-m['final'][j]) for j in m['requested'])>6:raise RuntimeError('tracking deviation stop')
 time.sleep(1)
print(recording.stop_recording(success=True,notes='Vertical pregrasp at shifted cube3, visually inspect before close'))