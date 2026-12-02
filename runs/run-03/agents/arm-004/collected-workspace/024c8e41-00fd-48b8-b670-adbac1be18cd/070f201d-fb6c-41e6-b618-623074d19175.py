import robot_resources as r,recording
recording.start_recording('Lift and recenter after missed cube1 closure')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.145,.315,.10],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
 print(r.move(bus,{'gripper':50},seconds=3))
 s=r.state(bus);p=r.cartesian_plan([.145,.343,.10],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=4,precision=True))
print(recording.stop_recording(success=True,notes='Raised open gripper and shifted aperture toward cube; no object held'))