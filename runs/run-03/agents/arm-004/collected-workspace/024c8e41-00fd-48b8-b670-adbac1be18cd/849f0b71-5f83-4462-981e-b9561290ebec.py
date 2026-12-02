import robot_resources as r,recording
recording.start_recording('Lower cube1 above clear left handoff')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.25,-.23,.075],s['joints'],s['limits'],tilt=60,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=7,precision=True))
print(recording.stop_recording(success=False,notes='Placement intermediate height; inspect separation from cube4'))