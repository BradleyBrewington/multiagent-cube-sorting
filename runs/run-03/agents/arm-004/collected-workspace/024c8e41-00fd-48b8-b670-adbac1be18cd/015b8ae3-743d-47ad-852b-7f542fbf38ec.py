import robot_resources as r,recording
recording.start_recording('Approach cube1 with level jaw aperture')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':55},seconds=3))
 s=r.state(bus);p=r.cartesian_plan([.175,.39,.105],s['joints'],s['limits'],tilt=70,roll=16,offset=[-.005729,.024335,0]);print('axis',p['aperture_axis_base']);print(r.move(bus,p['joints'],seconds=9,precision=True))
print(recording.stop_recording(success=True,notes='High approach with horizontal aperture; no grasp yet'))