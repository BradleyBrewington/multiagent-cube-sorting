import robot_resources as r,recording,math,numpy as np,json
recording.start_recording('Place cube2 at left handoff and park empty arm')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.14,-.25,.026],s['joints'],s['limits'],axis=[0,0,-1],roll=164.724,offset=[0,-.032,0]);print('down',r.move(bus,p['joints'],4,precision=True))
 print('release',r.move(bus,{'gripper':50},2))
 s=r.state(bus);p=r.cartesian_plan([.14,-.25,.11],s['joints'],s['limits'],tilt=25,roll=164.724,offset=[0,-.032,0]);print('raise',r.move(bus,p['joints'],5,precision=True))
 s=r.state(bus);q=json.load(open('capabilities.json'))['parking_joints_deg'];heights=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)];print('park path minz',min(heights));assert min(heights)>.07
 print('park',r.move(bus,q,8,precision=True));print('final',r.state(bus)['joints'])
recording.stop_recording(success=True,notes='Cube2 placed at left handoff; empty arm parked, awaiting scene confirmation')