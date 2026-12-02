import robot_resources as r,recording,json,numpy as np
recording.start_recording('Park arm008 after completed sorting')
with r.hardware() as b:
 s=r.state(b);q=json.load(open('capabilities.json'))['parking_joints_deg'];zs=[r.tool_pose({j:s['joints'][j]+f*(v-s['joints'][j]) for j,v in q.items()})[2,3] for f in np.linspace(0,1,61)];print('min_z',min(zs));assert min(zs)>.11
 print(r.move(b,{**q,'gripper':50},9,precision=True))
recording.stop_recording(success=True,notes='Arm parked empty after cube4 final placement')