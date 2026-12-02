import robot_resources as r,recording
recording.start_recording('Short guarded inward contact sweep for cube2')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.16,.384,.055],s['joints'],s['limits'],tilt=70,roll=16.25);print(r.move(bus,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Short contact sweep only; inspect cube movement')