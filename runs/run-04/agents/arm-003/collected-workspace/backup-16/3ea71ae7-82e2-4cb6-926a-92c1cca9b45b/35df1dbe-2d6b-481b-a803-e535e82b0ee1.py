import robot_resources as r,recording,numpy as np,time
recording.start_recording('Grasp cube3 vertically and lift')
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g['feedback'],g['state']['joints']['gripper'])
 if not g['feedback']['controller_contact_detected']:raise RuntimeError('No contact')
 s=r.state(bus);p=r.cartesian_plan([.2363,-.0044,.08],s['joints'],s['limits'],tilt=0,roll=12,offset=(np.array([.88276,.46982,0])*.032).tolist());print(r.move(bus,p['joints'],4,precision=True));time.sleep(1)
print(recording.stop_recording(success=True,notes='Vertical grasp contact candidate and lift completed; camera follows'))