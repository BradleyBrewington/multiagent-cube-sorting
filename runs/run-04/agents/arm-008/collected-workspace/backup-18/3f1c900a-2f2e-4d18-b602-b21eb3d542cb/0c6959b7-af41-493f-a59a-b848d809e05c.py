import robot_resources as r,recording
recording.start_recording('Check cube2 possible transport slip by retracting')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},2))
 s=r.state(bus);p=r.cartesian_plan([.23,-.12,.095],s['joints'],s['limits'],tilt=10,roll=40,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
print(recording.stop_recording(success=True,notes='Open/retract for fresh cube localization after possible slip'))