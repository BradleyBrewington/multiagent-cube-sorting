import robot_resources as r,recording
recording.start_recording('Carry cube4 from left handoff across center at height')
with r.hardware() as bus:
 for xyz,tilt in [([.18,-.18,.18],50),([.22,0,.18],60)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=16,offset=[-.005729,.024335,0]);res=r.move(bus,p['joints'],seconds=9,precision=True);print(res)
  if max(abs(res['final'][j]-v) for j,v in res['requested'].items())>4:raise RuntimeError('Tracking pause')
print(recording.stop_recording(success=False,notes='Cube4 high central transit; placement not complete'))