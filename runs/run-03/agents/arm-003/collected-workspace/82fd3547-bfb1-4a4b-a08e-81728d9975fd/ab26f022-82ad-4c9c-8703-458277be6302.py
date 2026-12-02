import robot_resources as r,recording
recording.start_recording(task='Descend to cube1 side grasp')
with r.hardware() as bus:
 for z in [.05,.035]:
  s=r.state(bus);p=r.cartesian_plan([.25,.267,z],s['joints'],s['limits'],tilt=45,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=2,precision=True))
print(recording.stop_recording(success=False,notes='Cube1 pregrasp descent for visual check'))