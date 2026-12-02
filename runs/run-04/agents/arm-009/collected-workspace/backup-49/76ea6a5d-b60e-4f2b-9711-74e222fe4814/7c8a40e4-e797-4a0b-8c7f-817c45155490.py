import robot_resources as r, recording, json, numpy as np
recording.start_recording('Withdraw safely and park after final bounded sidepush')
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.18,-.275,.13],s['joints'],s['limits'],tilt=45,roll=0)
 o=r.move(bus,p['joints'],5,precision=True)
 print('Raise',o)
 assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<3
 s=r.state(bus)
 q=json.load(open('capabilities.json'))['parking_joints_deg']
 heights=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)]
 print('Park path minimum model height',min(heights))
 assert min(heights)>.07
 print('Park',r.move(bus,q,8,precision=True))
 print('Open',r.move(bus,{'gripper':50},2))
recording.stop_recording(success=True,notes='Final bounded sidepush complete; parked and ready to release. Overall sorting not yet accomplished.')