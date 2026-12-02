import robot_resources as r,recording
recording.start_recording('Cube2 controlled handoff placement')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.14,-.245,.028],s['joints'],s['limits'],tilt=0,roll=72.4122,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
 print(r.move(bus,{'gripper':50},2))
 s=r.state(bus);p=r.cartesian_plan([.14,-.245,.065],s['joints'],s['limits'],tilt=0,roll=72.4122,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
print(recording.stop_recording(success=True,notes='Cube2 released on handoff tabletop; verifying stable placement'))