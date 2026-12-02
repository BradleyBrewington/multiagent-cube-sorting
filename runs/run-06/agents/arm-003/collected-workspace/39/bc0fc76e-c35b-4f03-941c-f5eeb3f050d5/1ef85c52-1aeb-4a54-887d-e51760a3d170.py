import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Visual approach cube3, stage above cube')
 s=r.state(b);p=r.cartesian_plan([.3035,.007,.06],s['joints'],s['limits'],tilt=30,roll=-45,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=7,precision=True));print('actualtip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='Approach only; inspecting before contact')