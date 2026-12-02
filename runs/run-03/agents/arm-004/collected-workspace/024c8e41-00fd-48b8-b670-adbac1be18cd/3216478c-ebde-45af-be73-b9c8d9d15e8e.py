import robot_resources as r,recording
recording.start_recording('Set cube1 onto left handoff tabletop')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.25,-.23,.035],s['joints'],s['limits'],tilt=60,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=False,notes='Lowered cube1 for supported release; camera check before opening'))