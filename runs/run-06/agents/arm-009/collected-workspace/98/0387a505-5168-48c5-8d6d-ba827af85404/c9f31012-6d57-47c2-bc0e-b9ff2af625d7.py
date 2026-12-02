import robot_resources as r,recording
recording.start_recording('Lower cube2 toward tabletop handoff')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.15,-.375,.065],s['joints'],s['limits'],tilt=60,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],8,precision=True));print(r.state(b)['tip_xyz_m'])
recording.stop_recording(success=False,notes='Inspect table clearance before final lowering')