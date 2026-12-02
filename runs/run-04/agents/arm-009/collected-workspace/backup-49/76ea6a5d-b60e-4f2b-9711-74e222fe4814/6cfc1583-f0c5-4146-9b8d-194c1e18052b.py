import robot_resources as r,recording
recording.start_recording('Recover cube2 using staged extended approach')
with r.hardware() as bus:
 for xyz,tilt in [([.25,-.335,.10],55),([.25,-.335,.065],50),([.25,-.335,.03],45)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=177.2,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Recovery descent awaiting visual check')