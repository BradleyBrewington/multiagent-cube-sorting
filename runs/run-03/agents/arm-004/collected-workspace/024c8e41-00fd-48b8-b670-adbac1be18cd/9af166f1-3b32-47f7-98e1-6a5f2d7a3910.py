import robot_resources as r,recording
recording.start_recording('Lower level jaws beside cube4')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.16,-.205,.035],s['joints'],s['limits'],tilt=40,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=False,notes='Contact-level alignment before adaptive closure'))