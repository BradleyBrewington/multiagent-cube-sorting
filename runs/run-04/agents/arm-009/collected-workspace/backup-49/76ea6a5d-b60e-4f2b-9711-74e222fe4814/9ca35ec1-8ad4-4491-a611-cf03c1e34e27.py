import robot_resources as r, recording, json, numpy as np
recording.start_recording('Safe parking from clear withdrawn pose after tracking stop')
with r.hardware() as bus:
 s=r.state(bus)
 print('Initial',s)
 q=json.load(open('capabilities.json'))['parking_joints_deg']
 heights=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)]
 print('Park path minimum model height',min(heights))
 assert min(heights)>.07
 o=r.move(bus,q,12,precision=True)
 print('Park',o)
 assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<3
 print('Open',r.move(bus,{'gripper':50},2))
recording.stop_recording(success=True,notes='Arm parked; overall cube ordering incomplete')