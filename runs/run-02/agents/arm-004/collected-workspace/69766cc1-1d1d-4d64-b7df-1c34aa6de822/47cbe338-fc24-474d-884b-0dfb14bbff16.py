import robot_resources as r,numpy as np,recording
print(recording.start_recording('Cube3 adaptive grasp and12mm test lift'))
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g['feedback'],g['state']['joints']['gripper'],g['state']['faults'])
 if g['feedback']['outcome']=='contact_candidate':
  s=r.state(bus);p=r.cartesian_plan([.208,-.270,.048],s['joints'],s['limits'],tilt=35,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
  m=r.move(bus,p['joints'],3,precision=True);print('lift',m['precision'],m['state']['joints'],m['state']['faults'])
recording.stop_recording(False,'Retention pending camera verification')