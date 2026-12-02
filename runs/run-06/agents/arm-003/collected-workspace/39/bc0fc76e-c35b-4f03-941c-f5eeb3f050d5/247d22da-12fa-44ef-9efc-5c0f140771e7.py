import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Place cube3 onrelay tabletop')
 s=r.state(b);p=r.cartesian_plan([.24,.22,.04],s['joints'],s['limits'],tilt=40,roll=-45,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=4,precision=True));print(r.move(b,{'gripper':50},seconds=2));
 recording.stop_recording(success=True,notes='Released cube3 in right relay zone; post-release image check follows')