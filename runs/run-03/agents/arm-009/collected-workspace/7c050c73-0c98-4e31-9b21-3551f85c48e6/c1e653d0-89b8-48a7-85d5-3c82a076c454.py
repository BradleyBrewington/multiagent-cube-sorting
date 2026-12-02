import robot_resources as r,recording
recording.start_recording('Lower cube1 at left handoff')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.17,-.28,.045],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Lowered cube at handoff; release next')