import robot_resources as r,recording
recording.start_recording('Transport cube4 to rightmost final site')
with r.hardware() as b:
 for pt in [[.23,-.09,.14],[.263,-.008,.14]]:
  s=r.state(b);assert not any(s['faults'].values());p=r.cartesian_plan(pt,s['joints'],s['limits'],tilt=35,roll=3,offset=[0,-.025,0]);m=r.move(b,p['joints'],5,precision=True);print(m);assert max(abs(m['final'][j]-v) for j,v in m['requested'].items())<2
recording.stop_recording(success=False,notes='Cube4 transported to final hover; release pending')