import robot_resources as r,recording
recording.start_recording(task='Grasp and test lift cube 1')
with r.hardware() as bus:
 print('grasp',r.grip(bus))
 s=r.state(bus);p=r.cartesian_plan([.270,-.079,.080],s['joints'],s['limits'],tilt=0,roll=60,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Test lift completed; awaiting image verification')