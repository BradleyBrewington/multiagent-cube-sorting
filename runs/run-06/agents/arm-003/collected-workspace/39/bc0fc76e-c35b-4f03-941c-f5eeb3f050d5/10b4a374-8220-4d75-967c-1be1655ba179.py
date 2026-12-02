import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Lift retained cube3 into clear transport height')
 s=r.state(b);p=r.cartesian_plan([.275,.007,.12],s['joints'],s['limits'],tilt=40,roll=-45,offset=[.0221,.01175,0]);print('pathmin',p['minimum_interpolated_tip_z_m']);print(r.move(b,p['joints'],seconds=7,precision=True));print('actualtip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='Lift staged; visual check beforelateral transit')