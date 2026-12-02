import robot_resources as r,recording
recording.start_recording('Cube 2 vertical descent with outward correction')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.279,-.010,.030],s['joints'],s['limits'],tilt=0,roll=40,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
print(recording.stop_recording(success=True,notes='Vertical descent completed, checking before closure'))