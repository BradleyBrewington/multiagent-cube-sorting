import robot_resources as r, recording
recording.start_recording(task='Transfer held cube4 to right relay')
with r.hardware() as bus:
 for xyz in [[.26,.08,.14],[.21,.17,.14],[.18,.23,.12],[.18,.23,.065],[.18,.23,.040]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=2.5,precision=True))
print(recording.stop_recording(success=False,notes='Held cube4 at relay descent; release pending visual check'))