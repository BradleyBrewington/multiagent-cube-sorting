import robot_resources as r,recording
print(recording.start_recording('Cube 2 revised vertical pregrasp'))
with r.hardware() as bus:
 for xyz,tilt in [([.276,-.020,.105],20),([.276,-.020,.067],0)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=15,offset=[0,-.030,0]);print('plan',p);out=r.move(bus,p['joints'],4,precision=True);print(out)
  assert max(abs(out['requested'][j]-out['final'][j]) for j in p['joints'])<1.5
print(recording.stop_recording(success=False,notes='Revised pregrasp only; no closure yet'))