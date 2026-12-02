import robot_resources as r,recording
recording.start_recording('Cube1 final approach')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.192,.164,.045],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Final approach; verification before closure')