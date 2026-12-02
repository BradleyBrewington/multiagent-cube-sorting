import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Approach shifted cube3 above contact')
 s=r.state(b);p=r.cartesian_plan([.1956,.1664,.06],s['joints'],s['limits'],tilt=20,roll=-15,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=6,precision=True))
 recording.stop_recording(success=False,notes='Lowhover visualcheck')