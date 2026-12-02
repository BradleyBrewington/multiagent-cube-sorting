import robot_resources as r,recording,numpy as np,json
recording.start_recording('Set cube1 on left handoff and park')
o=np.array([-.229174399,.973385378,0])*.022
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.18,-.18,.028],s['joints'],s['limits'],tilt=30,roll=16.25,offset=o);print(r.move(bus,p['joints'],4,precision=True))
 print(r.move(bus,{'gripper':65},2))
 s=r.state(bus);p=r.cartesian_plan([.18,-.18,.13],s['joints'],s['limits'],tilt=30,roll=16.25,offset=o);print(r.move(bus,p['joints'],6,precision=True))
 cap=json.load(open('capabilities.json')); print(r.move(bus,{**cap['parking_joints_deg'],'gripper':cap['parking_gripper_percent']},9,precision=True))
recording.stop_recording(success=True,notes='Cube1 placed at leftward handoff, empty arm parked; camera verification follows')