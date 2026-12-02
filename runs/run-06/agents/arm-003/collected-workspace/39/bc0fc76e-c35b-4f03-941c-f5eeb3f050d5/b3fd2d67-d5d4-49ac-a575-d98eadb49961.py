import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Low approach shifted cube3')
 s=r.state(b);p=r.cartesian_plan([.1956,.1664,.032],s['joints'],s['limits'],tilt=20,roll=-15,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=5,precision=True));print('tip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='Aligned low; closure pending')