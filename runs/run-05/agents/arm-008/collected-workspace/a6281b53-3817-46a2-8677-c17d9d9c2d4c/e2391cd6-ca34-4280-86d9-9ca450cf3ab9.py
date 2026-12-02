import robot_resources as r,recording
print(recording.start_recording('Cube 2 approach: descend to pregrasp height'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.275,-.054,.065],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print('plan',p)
 print(r.move(bus,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='Approach phase only, grasp not yet attempted'))