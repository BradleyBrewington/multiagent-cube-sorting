import robot_resources as r,recording
recording.start_recording('Grasp cube4 with level aperture and lift')
with r.hardware() as bus:
 g=r.grip(bus);print(g['feedback']);print('gripper',g['state']['joints']['gripper'])
 if g['feedback'].get('controller_contact_detected') and not any(g['state']['faults'].values()):
  s=r.state(bus);p=r.cartesian_plan([.16,-.205,.12],s['joints'],s['limits'],tilt=40,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=7,precision=True))
print(recording.stop_recording(success=False,notes='Closure and conditional lift; fresh retention verification required'))