import robot_resources as r,recording
recording.start_recording('Lower open jaws to cube1 side level')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.145,.315,.035],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=True,notes='Open jaws lowered; fresh visual assessment before grasp'))