import robot_resources as r,recording,json,numpy as np
recording.start_recording('Park empty arm008 after cube1 handoff')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.25,-.10,.13],s['joints'],s['limits'],tilt=30,roll=22,offset=[0,-.025,0]);m=r.move(b,p['joints'],5,precision=True);print(m)
 s=r.state(b);q=json.load(open('capabilities.json'))['parking_joints_deg'];zs=[r.tool_pose({j:s['joints'][j]+f*(v-s['joints'][j]) for j,v in q.items()})[2,3] for f in np.linspace(0,1,61)];print('min_z',min(zs));assert min(zs)>.10
 print(r.move(b,{**q,'gripper':50},8,precision=True))
recording.stop_recording(success=True,notes='Parked empty, handoff cube1 on table')