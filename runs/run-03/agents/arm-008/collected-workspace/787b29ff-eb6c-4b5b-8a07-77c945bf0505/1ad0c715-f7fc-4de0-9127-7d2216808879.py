import robot_resources as r,recording
recording.start_recording('Transport retained cube1 to left handoff')
with r.hardware() as b:
 for pt,tilt in [([.25,-.10,.13],30),([.20,-.20,.13],30),([.17,-.28,.12],40)]:
  s=r.state(b);assert not any(s['faults'].values());p=r.cartesian_plan(pt,s['joints'],s['limits'],tilt=tilt,roll=22,offset=[0,-.025,0]);m=r.move(b,p['joints'],4,precision=True);print(m);assert max(abs(m['final'][j]-v) for j,v in m['requested'].items())<2
recording.stop_recording(success=False,notes='Transport to handoff hover, placement remains')