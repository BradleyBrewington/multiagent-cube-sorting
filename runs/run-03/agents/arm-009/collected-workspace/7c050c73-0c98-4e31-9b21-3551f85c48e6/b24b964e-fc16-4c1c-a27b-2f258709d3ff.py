import robot_resources as r,recording
recording.start_recording('Cube4 side contact descent')
with r.hardware() as bus:
 s=r.state(bus);b=dict(s['limits']);b['elbow_flex']=[-85,98];p=r.cartesian_plan([.17,-.31,.035],s['joints'],b,tilt=45,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Side descent complete, closure pending')