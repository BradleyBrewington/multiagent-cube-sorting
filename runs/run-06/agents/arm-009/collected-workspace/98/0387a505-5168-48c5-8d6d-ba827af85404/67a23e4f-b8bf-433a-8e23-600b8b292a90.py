import robot_resources as r,recording
recording.start_recording('Cube2 vertical full-face pregrasp')
with r.hardware() as b:
 print(r.move(b,{'gripper':50},3))
 s=r.state(b);p=r.cartesian_plan([.223,.160,.08],s['joints'],s['limits'],tilt=0,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],9,precision=True))
recording.stop_recording(success=False,notes='Observe alignment before descent')