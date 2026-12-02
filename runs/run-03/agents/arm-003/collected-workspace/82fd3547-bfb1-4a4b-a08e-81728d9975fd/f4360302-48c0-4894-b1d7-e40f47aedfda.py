import robot_resources as r, recording
recording.start_recording(task='Approach cube4')
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.300,.005,.075],s['joints'],s['limits'],tilt=30,roll=-20,offset=[.024,.013,0])
 print(r.move(bus,p['joints'],seconds=3,precision=True))
print(recording.stop_recording(success=False,notes='Intermediate approach; object not yet grasped'))