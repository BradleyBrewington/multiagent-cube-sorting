import robot_resources as r,recording
recording.start_recording('Cube2 actual40mm lift verification')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.223,.160,.070],s['joints'],s['limits'],tilt=0,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],7,precision=True));print(r.state(b)['tip_xyz_m'])
recording.stop_recording(success=False,notes='Inspect retention before transport')