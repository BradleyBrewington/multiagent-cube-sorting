import robot_resources as r,recording
recording.start_recording(task='Descend to grasp cube 1')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.270,-.079,.031],s['joints'],s['limits'],tilt=0,roll=60,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Aligned grasp descent; awaiting visual check')