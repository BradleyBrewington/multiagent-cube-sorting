import robot_resources as r,recording
recording.start_recording('Final cube4 approach from left handoff')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.162,-.188,.13],s['joints'],s['limits'],tilt=35,roll=3,offset=[0,-.025,0]);print(r.move(b,p['joints'],7,precision=True))
recording.stop_recording(success=False,notes='High approach; grasp pending')