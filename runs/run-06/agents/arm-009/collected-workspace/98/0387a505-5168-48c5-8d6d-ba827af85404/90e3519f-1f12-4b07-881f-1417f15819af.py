import robot_resources as r,recording
recording.start_recording('Release missed cube1 grasp and clear for visual alignment')
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 s=r.state(b);p=r.cartesian_plan([.27,-.003,.125],s['joints'],s['limits'],tilt=30,roll=-25,offset=[0,-.025,0]);print(r.move(b,p['joints'],6,precision=True))
recording.stop_recording(success=True,notes='Released edge contact and retracted')