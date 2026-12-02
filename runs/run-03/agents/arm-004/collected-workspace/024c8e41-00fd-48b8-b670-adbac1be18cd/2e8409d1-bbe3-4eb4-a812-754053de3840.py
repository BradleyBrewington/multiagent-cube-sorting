import robot_resources as r,recording
recording.start_recording('Carry cube4 to right-neighbor handoff at height')
with r.hardware() as bus:
 for xyz,tilt in [([.18,.24,.16],60),([.15,.37,.12],70)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=16,offset=[-.005729,.024335,0]);res=r.move(bus,p['joints'],seconds=10,precision=True);print(res)
  if max(abs(res['final'][j]-v) for j,v in res['requested'].items())>4:raise RuntimeError('Tracking pause')
print(recording.stop_recording(success=False,notes='Cube4 held at right handoff staging height; lowered release pending'))