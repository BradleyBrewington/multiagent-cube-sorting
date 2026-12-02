import robot_resources as r,recording
recording.start_recording('Descend with open jaws around cube4')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.181,-.307,.04],s['joints'],s['limits'],tilt=40,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=True,notes='Contact-level descent; inspect before closing'))