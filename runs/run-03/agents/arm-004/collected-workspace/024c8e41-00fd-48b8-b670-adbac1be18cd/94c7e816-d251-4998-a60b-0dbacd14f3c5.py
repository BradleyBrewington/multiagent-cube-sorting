import robot_resources as r,recording
recording.start_recording('Lift open gripper clear of cube4 for revised alignment')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.194,-.275,.09],s['joints'],s['limits'],tilt=40,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=True,notes='Open gripper lifted after cube shifted; no retained grasp'))