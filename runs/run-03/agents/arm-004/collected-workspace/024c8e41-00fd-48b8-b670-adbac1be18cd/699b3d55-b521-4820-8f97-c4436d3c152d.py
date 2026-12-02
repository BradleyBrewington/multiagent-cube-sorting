import robot_resources as r,recording
recording.start_recording('Inward lift at unchanged level-jaw orientation')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.16,.35,.13],s['joints'],s['limits'],tilt=80,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=8,precision=True));print(r.state(bus)['joints'])
print(recording.stop_recording(success=False,notes='Inward lift executed; retained-object verification required from fresh images'))