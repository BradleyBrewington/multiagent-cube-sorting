import robot_resources as r,recording
recording.start_recording('Level side grasp and short lift of cube1')
with r.hardware() as bus:
 g=r.grip(bus);print('feedback',g['feedback']);print('gripper',g['state']['joints']['gripper'])
 if g['feedback'].get('controller_contact_detected') and not any(g['state']['faults'].values()):
  s=r.state(bus);p=r.cartesian_plan([.155,.425,.085],s['joints'],s['limits'],tilt=80,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=5,precision=True))
print(recording.stop_recording(success=False,notes='Side closure and conditional short lift; camera retention check next'))