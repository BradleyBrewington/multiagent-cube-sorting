import robot_resources as r,recording
recording.start_recording('Bounded extension with cube1')
with r.hardware() as bus:
 s=r.state(bus);print('start',s['tip_xyz_m']);b=dict(s['limits']);b['elbow_flex']=[-85,98];p=r.cartesian_plan([.14,-.37,.09],s['joints'],b,tilt=50,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],6,precision=True));print('end',r.state(bus)['tip_xyz_m'])
recording.stop_recording(success=False,notes='Extension adjusted from measured pose; held cube check')