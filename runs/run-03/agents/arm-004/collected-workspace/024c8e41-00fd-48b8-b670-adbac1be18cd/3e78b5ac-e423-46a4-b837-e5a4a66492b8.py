import robot_resources as r,recording
recording.start_recording('Lower cube4 toward right handoff tabletop')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.15,.37,.045],s['joints'],s['limits'],tilt=70,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=7,precision=True))
print(recording.stop_recording(success=False,notes='Cube4 lowered for release; checking table support'))