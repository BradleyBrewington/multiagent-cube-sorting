import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Carry retained cube3 to improved relay')
 s=r.state(b);p=r.cartesian_plan([.18,.30,.12],s['joints'],s['limits'],tilt=45,roll=-15,offset=[.0221,.01175,0]);print('minz',p['minimum_interpolated_tip_z_m']);print(r.move(b,p['joints'],seconds=10,precision=True));print('tip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='Transport done; observe beforelowering')