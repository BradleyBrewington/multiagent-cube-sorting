import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Grip and testlift shiftedcube3')
 g=r.grip(b);print('grip',g['feedback'],g['state']['joints']['gripper'])
 if g['feedback']['outcome']!='contact_candidate': raise RuntimeError('No contact candidate')
 s=r.state(b);p=r.cartesian_plan([.1956,.1664,.08],s['joints'],s['limits'],tilt=20,roll=-15,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=6,precision=True))
 recording.stop_recording(success=False,notes='Grip andtestlift complete; retention imagepending')