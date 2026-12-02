import robot_resources as r,recording
print(recording.start_recording('Cube2 recovery side contact descent'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.305,-.168,.028],s['joints'],s['limits'],tilt=45,roll=25,offset=[0,-.027,0]);print(r.move(b,p['joints'],3,precision=True))
print(recording.stop_recording(success=False,notes='Low recovery approach awaiting visual inspection.'))