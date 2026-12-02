import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Test lift cube3')
 s=r.state(b);p=r.cartesian_plan([.3035,.007,.068],s['joints'],s['limits'],tilt=30,roll=-45,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=5,precision=True));print('actualtip',r.state(b)['tip_xyz_m'])
 recording.stop_recording(success=False,notes='40mm testlift; retention to bechecked visually')