import robot_resources as r,recording,numpy as np
recording.start_recording('Transport retained cube1 leftward to shared handoff')
o=np.array([-.229174399,.973385378,0])*.022
with r.hardware() as bus:
 for xyz in [[.25,.048,.13],[.23,-.06,.13],[.18,-.18,.13],[.18,-.18,.055]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=16.25,offset=o)
  a=r.move(bus,p['joints'],5,precision=True);print(a)
  if any(abs(a['requested'][j]-a['final'][j])>2 for j in a['requested']): raise RuntimeError('Tracking residual')
recording.stop_recording(success=False,notes='Retained cube transported above handoff; placement inspection follows')