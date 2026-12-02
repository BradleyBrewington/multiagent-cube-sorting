import robot_resources as r,numpy as np,recording
recording.start_recording('Place cube1 at left staging area')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.275,-.185,.042],s['joints'],s['limits'],tilt=50,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],2,precision=True);print('descent',m['precision'],m['state']['faults'])
 if m['precision']['reached']:
  print('open',r.move(bus,{'gripper':50},2)['state']['joints'])
recording.stop_recording(False,'Placement released; waiting for current view before final verdict')