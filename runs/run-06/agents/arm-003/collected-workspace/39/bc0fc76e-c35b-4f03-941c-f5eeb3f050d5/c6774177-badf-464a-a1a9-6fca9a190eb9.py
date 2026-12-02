import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Lower cube3 at improved relay, separate fromcube1')
 s=r.state(b);p=r.cartesian_plan([.18,.30,.06],s['joints'],s['limits'],tilt=45,roll=-15,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=7,precision=True));print('tip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='Lowering staged; checkclearancefromcube1')