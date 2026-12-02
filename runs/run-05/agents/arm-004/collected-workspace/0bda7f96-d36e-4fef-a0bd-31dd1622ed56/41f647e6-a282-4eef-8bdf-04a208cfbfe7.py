import robot_resources as r,recording,json,numpy as np
recording.start_recording('Park empty arm after cube4 placement')
c=json.load(open('capabilities.json'));q=c['parking_joints_deg']
with r.hardware() as bus:
 s=r.state(bus)
 zs=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)]
 print('minimum nominal fixed-tip path z',min(zs))
 if min(zs)<.06: raise RuntimeError('Parking path too low')
 print(r.move(bus,q,8,precision=True))
 print(r.move(bus,{'gripper':c['parking_gripper_percent']},1))
 print(r.state(bus)['joints'])
recording.stop_recording(success=True,notes='Empty arm parked after cube4 rightward placement')