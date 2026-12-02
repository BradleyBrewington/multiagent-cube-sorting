import robot_resources as r,recording
recording.start_recording('Cube2 leftward transport first segment preserving vertical grasp')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.23,-.12,.065],s['joints'],s['limits'],tilt=0,roll=40,offset=[0,-.032,0]);print(r.move(bus,p['joints'],7,precision=True));print(r.state(bus)['joints'])
print(recording.stop_recording(success=True,notes='First leftward transport segment complete'))