import robot_resources as r,recording
recording.start_recording('Small outward alignment of level jaws around cube1')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.17,.41,.045],s['joints'],s['limits'],tilt=70,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=True,notes='Jaw plane aligned toward cube1; no closure yet'))