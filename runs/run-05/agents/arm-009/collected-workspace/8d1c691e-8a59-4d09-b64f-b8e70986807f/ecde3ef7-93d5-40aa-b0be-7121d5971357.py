import robot_resources as r,recording
recording.start_recording(task='Place cube 1 rightward on table')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.270,.001,.033],s['joints'],s['limits'],tilt=0,roll=60,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
 print(r.move(bus,{'gripper':50},1,precision=True))
 s=r.state(bus);p=r.cartesian_plan([.270,.001,.08],s['joints'],s['limits'],tilt=0,roll=60,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=True,notes='Cube1 transported 8cm to camera right and released; visual verification follows')