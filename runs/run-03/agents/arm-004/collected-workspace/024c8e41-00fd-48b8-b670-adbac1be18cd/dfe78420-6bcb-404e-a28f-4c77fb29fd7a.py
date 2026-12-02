import robot_resources as r,recording
recording.start_recording('Carry retained cube1 across station toward left handoff')
with r.hardware() as bus:
 for xyz,tilt in [([.22,0,.18],60),([.23,-.25,.15],60)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=16,offset=[-.005729,.024335,0]);print('minheight',p['minimum_interpolated_tip_z_m']);res=r.move(bus,p['joints'],seconds=10,precision=True);print(res)
  if max(abs(res['final'][j]-v) for j,v in res['requested'].items())>4: raise RuntimeError('Tracking residual: pause and observe')
print(recording.stop_recording(success=False,notes='High transfer toward left handoff; placement pending'))