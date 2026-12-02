import robot_resources as r,recording
recording.start_recording('Carry cube1 inward at high clearance')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.20,.20,.18],s['joints'],s['limits'],tilt=70,roll=16,offset=[-.005729,.024335,0]);print('minheight',p['minimum_interpolated_tip_z_m']);print(r.move(bus,p['joints'],seconds=12,precision=True))
print(recording.stop_recording(success=False,notes='High inward transit executed; overall relay still in progress'))