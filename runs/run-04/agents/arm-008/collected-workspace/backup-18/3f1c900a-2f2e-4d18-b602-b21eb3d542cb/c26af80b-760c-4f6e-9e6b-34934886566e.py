import robot_resources as r,recording
recording.start_recording('Cube2 intermediate vertical descent')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.233,-.104,.025],s['joints'],s['limits'],tilt=0,roll=30,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
print(recording.stop_recording(success=True,notes='Intermediate descent complete before regrasp'))