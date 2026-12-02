import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Release cube3 at improved safe relay')
 s=r.state(b);p=r.cartesian_plan([.14,.30,.04],s['joints'],s['limits'],tilt=45,roll=-15,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=4,precision=True));print(r.move(b,{'gripper':50},seconds=2))
 recording.stop_recording(success=True,notes='Released3 farther right andbehind1 atclearrelay')