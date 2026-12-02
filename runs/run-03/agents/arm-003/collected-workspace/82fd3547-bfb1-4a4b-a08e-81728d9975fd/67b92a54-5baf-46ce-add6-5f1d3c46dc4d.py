import robot_resources as r,recording
recording.start_recording(task='Align level jaws and approach cube4')
with r.hardware() as bus:
 for xyz,tilt,roll in [([.182,.155,.12],30,-45),([.182,.155,.08],10,0),([.182,.155,.05],0,0)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=2.5,precision=True))
print(recording.stop_recording(success=False,notes='Cube4 level-jaw pregrasp visual check'))