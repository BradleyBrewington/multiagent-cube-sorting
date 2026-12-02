import robot_resources as r,recording
recording.start_recording('Pause and release slipped cube2 on table for realignment')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},1))
 s=r.state(bus);p=r.cartesian_plan([.14,.21,.11],s['joints'],s['limits'],tilt=20,roll=24,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Cube slipped during first short transfer; released low and raised empty')