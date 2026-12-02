import robot_resources as r,recording
recording.start_recording(task='Place cube1 at leftmost final position')
with r.hardware() as bus:
 for xyz,tilt in [([.29,.18,.15],45),([.30,.08,.15],40),([.30,.005,.13],30),([.30,.005,.06],30),([.30,.005,.040],30)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=2.5,precision=True))
print(recording.stop_recording(success=False,notes='Cube1 at final descent; release pending camera check'))