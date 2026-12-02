import robot_resources as r,recording
recording.start_recording('Final outward alignment for level side grasp')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.155,.425,.055],s['joints'],s['limits'],tilt=80,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=True,notes='Gripper aligned near opposite side faces at slightly raised height'))