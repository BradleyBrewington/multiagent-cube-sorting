import robot_resources as r,recording
recording.start_recording('Cube1 wrist image alignment')
with r.hardware() as bus:
 for xyz in [[.192,.164,.08],[.20,.192,.08],[.20,.192,.035]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Aligned cube toward wrist center; checking contact')