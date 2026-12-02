import robot_resources as r,recording
recording.start_recording('Cube4 inward high retention verification')
with r.hardware() as bus:
 s=r.state(bus);b=dict(s['limits']);b['elbow_flex']=[-85,98];p=r.cartesian_plan([.19,-.22,.16],s['joints'],b,tilt=45,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],6,precision=True));print('tip',r.state(bus)['tip_xyz_m'])
recording.stop_recording(success=False,notes='High inward transfer for retention verification')