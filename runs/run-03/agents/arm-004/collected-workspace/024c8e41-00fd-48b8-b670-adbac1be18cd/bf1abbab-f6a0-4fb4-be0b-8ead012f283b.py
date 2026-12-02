import robot_resources as r,recording
recording.start_recording('Level-jaw descent toward cube1 side faces')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.175,.39,.045],s['joints'],s['limits'],tilt=70,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=6,precision=True))
print(recording.stop_recording(success=True,notes='Approach descended with level aperture; inspect side overlap'))