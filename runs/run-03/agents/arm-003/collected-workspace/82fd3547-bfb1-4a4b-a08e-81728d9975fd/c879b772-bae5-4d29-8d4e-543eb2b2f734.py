import robot_resources as r, recording
recording.start_recording(task='Align jaws and descend toward cube4')
with r.hardware() as bus:
 for xyz in [[.3,.005,.10],[.3,.005,.060],[.3,.005,.035]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=-45,offset=[.024,.013,0]); print(r.move(bus,p['joints'],seconds=2,precision=True))
print(recording.stop_recording(success=False,notes='Aligned approach; pregrasp observation required'))