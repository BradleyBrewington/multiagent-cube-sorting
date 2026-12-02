import robot_resources as r,recording
recording.start_recording('Lower cube4 right handoff')
with r.hardware() as bus:
 s=r.state(bus);b=dict(s['limits']);b['elbow_flex']=[-85,98];p=r.cartesian_plan([.18,.30,.045],s['joints'],b,tilt=45,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Cube4 lowered, supported release next')