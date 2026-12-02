import robot_resources as r,recording
recording.start_recording('Short vertical lift of cube1 to verify retention')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.145,.343,.10],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=6,precision=True));print(r.state(bus)['joints'])
print(recording.stop_recording(success=False,notes='Lift executed; camera verification follows'))