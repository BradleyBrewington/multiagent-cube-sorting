import robot_resources as r,recording
recording.start_recording('Intermediate descent above cube1')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.145,.315,.075],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=6,precision=True))
print(recording.stop_recording(success=True,notes='Intermediate open approach; inspect cube clearance'))