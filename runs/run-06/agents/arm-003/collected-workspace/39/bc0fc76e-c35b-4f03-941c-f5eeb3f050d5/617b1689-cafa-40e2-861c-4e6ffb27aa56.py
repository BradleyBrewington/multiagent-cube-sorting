import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Lower cube3 into clear relay zone')
 s=r.state(b);p=r.cartesian_plan([.24,.22,.055],s['joints'],s['limits'],tilt=40,roll=-45,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=6,precision=True));print('actualtip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='Lowered heldcube3; visualcheck before release')