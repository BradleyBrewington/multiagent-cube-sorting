import robot_resources as r,recording
recording.start_recording('Cube1 high lift')
with r.hardware() as bus:
 s=r.state(bus);print('START',s['tip_xyz_m']);p=r.cartesian_plan([.125,.258,.13],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],5,precision=True));print('END',r.state(bus)['tip_xyz_m'])
recording.stop_recording(success=False,notes='High lift before transfer; verify retention')