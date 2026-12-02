import robot_resources as r,recording
recording.start_recording('Set cube2 on receiver tabletop and open')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.15,-.375,.050],s['joints'],s['limits'],tilt=60,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],5,precision=True));print(r.move(b,{'gripper':50},3))
recording.stop_recording(success=False,notes='Released cube2; inspect and retract next')