import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Carry cube3 rightward to shared relay')
 s=r.state(b);p=r.cartesian_plan([.24,.22,.12],s['joints'],s['limits'],tilt=40,roll=-45,offset=[.0221,.01175,0]);print('minz',p['minimum_interpolated_tip_z_m']);print(r.move(b,p['joints'],seconds=9,precision=True));print('actualtip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='Cube3 transportedright; placement pending')