import robot_resources as r,recording
recording.start_recording(task='Align cube 1 approach')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.270,-.079,.075],s['joints'],s['limits'],tilt=0,roll=60,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Approach only; cube not yet moved')