import robot_resources as r,recording,numpy as np
recording.start_recording('Raise empty tool after cube2 closure missed')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.081,.361,.12],s['joints'],s['limits'],tilt=50,roll=16.25,offset=np.array([-.229174399,.973385378,0])*.032);print(r.move(bus,p['joints'],6,precision=True));print(r.move(bus,{'gripper':60},2))
recording.stop_recording(success=True,notes='Empty tool raised and reoriented; cube2 remains on table')