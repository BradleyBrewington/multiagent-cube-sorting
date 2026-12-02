import robot_resources as r,recording
recording.start_recording('Center cube4 in level aperture during descent')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.16,-.205,.075],s['joints'],s['limits'],tilt=40,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=6,precision=True))
print(recording.stop_recording(success=False,notes='Intermediate descent with lateral visual alignment'))