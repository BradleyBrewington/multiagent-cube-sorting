import robot_resources as r,recording,numpy as np,time
recording.start_recording('Set cube1 in leftmost slot')
with r.hardware() as bus:
 for z in [.075,.04]:
  s=r.state(bus);p=r.cartesian_plan([.245,-.08,z],s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist())
  m=r.move(bus,p['joints'],4,precision=True);print(m)
  if max(abs(m['requested'][j]-m['final'][j]) for j in m['requested'])>6:raise RuntimeError('tracking deviation stop')
 print(r.move(bus,{'gripper':50},2));time.sleep(1)
 s=r.state(bus);p=r.cartesian_plan([.245,-.08,.13],s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist());print(r.move(bus,p['joints'],4,precision=True));time.sleep(1)
print(recording.stop_recording(success=True,notes='Cube1 set down and gripper withdrawn; visual confirmation follows'))