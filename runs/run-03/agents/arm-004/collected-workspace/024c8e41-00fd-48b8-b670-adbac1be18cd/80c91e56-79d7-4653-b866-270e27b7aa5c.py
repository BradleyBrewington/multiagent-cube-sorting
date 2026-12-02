import robot_resources as r,recording
recording.start_recording('Approach cube1 from right handoff for leftward relay')
with r.hardware() as bus:
 print(r.move(bus,{'shoulder_pan':-68.67},seconds=11,precision=True))
 s=r.state(bus);p=r.cartesian_plan([.145,.315,.14],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=15,precision=True))
print(recording.stop_recording(success=True,notes='High approach reached without contact'))