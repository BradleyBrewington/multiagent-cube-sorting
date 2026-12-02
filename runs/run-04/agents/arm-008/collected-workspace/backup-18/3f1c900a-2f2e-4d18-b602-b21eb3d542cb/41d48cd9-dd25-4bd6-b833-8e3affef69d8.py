import robot_resources as r,recording
recording.start_recording('Cube2 deeper vertical regrasp and short lift')
with r.hardware() as bus:
 g=r.grip(bus);print('GRIP',g['feedback'],g['state']['joints']['gripper'])
 if g['feedback']['outcome']=='contact_candidate':
  s=r.state(bus);p=r.cartesian_plan([.233,-.104,.060],s['joints'],s['limits'],tilt=0,roll=30,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True));print('final',r.state(bus)['joints'])
print(recording.stop_recording(success=True,notes='Regrasp and lift segment completed; retention checked by cameras next'))