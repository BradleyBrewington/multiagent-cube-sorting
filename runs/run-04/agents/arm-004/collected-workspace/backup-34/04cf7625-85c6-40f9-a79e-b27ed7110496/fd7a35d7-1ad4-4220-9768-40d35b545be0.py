import robot_resources as r,recording,numpy as np
print(recording.start_recording('Move cube1 to left shared handoff for numerical left-to-right sorting'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.246,.048,.12],s['joints'],s['limits'],tilt=30,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.022)
 print(r.move(bus,p['joints'],8,precision=True))
 print(r.move(bus,{'gripper':65},2))
 print(r.state(bus))