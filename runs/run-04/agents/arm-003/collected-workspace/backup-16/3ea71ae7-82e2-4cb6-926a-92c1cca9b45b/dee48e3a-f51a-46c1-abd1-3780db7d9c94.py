import robot_resources as r,recording,numpy as np,time
recording.start_recording('Grasp cube3 and lift for rightward handoff')
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g['feedback'],g['state']['joints']['gripper'])
 if not g['feedback']['controller_contact_detected']:raise RuntimeError('No contact')
 s=r.state(bus);p=r.cartesian_plan([.246,.043,.14],s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist())
 print(r.move(bus,p['joints'],4,precision=True));time.sleep(1)
print(recording.stop_recording(success=True,notes='Contact and lift completed; retention to be visually checked'))