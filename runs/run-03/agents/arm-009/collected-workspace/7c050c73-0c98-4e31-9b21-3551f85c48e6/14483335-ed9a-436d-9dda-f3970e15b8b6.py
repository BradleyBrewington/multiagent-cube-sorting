import robot_resources as r,recording
recording.start_recording('Cube1 final handoff lowering')
with r.hardware() as bus:
 s=r.state(bus);b=dict(s['limits']);b['elbow_flex']=[-85,98];p=r.cartesian_plan([.14,-.37,.05],s['joints'],b,tilt=50,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Lowered handoff for supported release')