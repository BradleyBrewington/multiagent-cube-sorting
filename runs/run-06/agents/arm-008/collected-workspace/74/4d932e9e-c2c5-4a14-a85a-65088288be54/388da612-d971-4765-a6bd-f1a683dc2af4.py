import robot_resources as r,recording
print(recording.start_recording('Cube2 radial full-width grasp attempt'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.326,-.151,.03],s['joints'],s['limits'],tilt=20,roll=90,offset=[0,-.03,0]);print(r.move(b,p['joints'],3,precision=True));print(r.grip(b))
print(recording.stop_recording(success=False,notes='Radial grasp closure performed; retention awaiting test lift.'))