import robot_resources as r,recording
print(recording.start_recording('Cube2 deeper longitudinal jaw placement'))
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 s=r.state(b);p=r.cartesian_plan([.333,-.173,.03],s['joints'],s['limits'],tilt=45,roll=25,offset=[0,-.039,0]);print(r.move(b,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='Advanced empty jaw along approach for deeper contact; inspection before closure.'))