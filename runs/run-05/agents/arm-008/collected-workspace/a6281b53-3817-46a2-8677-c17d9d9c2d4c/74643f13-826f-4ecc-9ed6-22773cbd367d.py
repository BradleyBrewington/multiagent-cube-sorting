import robot_resources as r,recording
print(recording.start_recording('Cube 2 descend to grasp height'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.275,-.054,.03],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True));print('state',r.state(bus))
print(recording.stop_recording(success=False,notes='At grasp approach; closure not yet attempted'))