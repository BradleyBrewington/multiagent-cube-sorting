import robot_resources as r,recording
recording.start_recording('Align fixed jaw outside cube4 face')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.194,-.275,.045],s['joints'],s['limits'],tilt=40,roll=39.43,offset=[-.005729,.024335,0]); print(r.move(bus,p['joints'],seconds=3,precision=True))
print(recording.stop_recording(success=True,notes='Small lateral correction to clear cube edge'))