import robot_resources as r,recording
recording.start_recording(task='Release cube1 final and approach cube4')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},seconds=2))
 for xyz,tilt in [([.30,.005,.15],30),([.20,.15,.15],30),([.182,.155,.08],30)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=3,precision=True))
print(recording.stop_recording(success=False,notes='Cube1 final placement complete; cube4 approach pending visual check'))