import robot_resources as r, recording
recording.start_recording(task='Grasp cube4 and test lift')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':22},seconds=2))
 print(r.grip(bus))
 s=r.state(bus);p=r.cartesian_plan([.300,.005,.10],s['joints'],s['limits'],tilt=30,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=3,precision=True))
print(recording.stop_recording(success=False,notes='Test lift; verify object retention in cameras'))