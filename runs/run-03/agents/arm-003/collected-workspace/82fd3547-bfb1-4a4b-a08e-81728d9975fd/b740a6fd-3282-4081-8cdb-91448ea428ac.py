import robot_resources as r,recording
recording.start_recording(task='Carry cube4 farther right for arm004')
with r.hardware() as bus:
 for xyz,tilt in [([.18,.17,.13],30),([.17,.24,.14],40),([.16,.30,.13],40),([.16,.30,.07],40),([.16,.30,.045],30)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=0,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=2.5,precision=True))
print(recording.stop_recording(success=False,notes='Cube4 extended relay descent awaiting visual placement check'))