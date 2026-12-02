import robot_resources as r,recording
recording.start_recording('Cube1 failed grip release and realign')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},2))
 for xyz in [[.180,.212,.08],[.17,.23,.08],[.17,.23,.02]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Failed closure released; deeper aligned approach')