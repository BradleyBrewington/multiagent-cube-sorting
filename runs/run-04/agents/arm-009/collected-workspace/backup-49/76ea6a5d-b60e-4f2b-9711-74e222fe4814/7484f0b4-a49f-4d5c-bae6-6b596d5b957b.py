import robot_resources as r,recording,numpy as np,json
recording.start_recording('Place cube2 at extended left handoff and park')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.12,-.35,.03],s['joints'],s['limits'],tilt=35,roll=170,offset=[0,-.032,0]);print('down',r.move(bus,p['joints'],4,precision=True));print('open',r.move(bus,{'gripper':50},2))
 for xyz in [[.12,-.35,.08],[.14,-.30,.12]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=35,roll=170,offset=[0,-.032,0]);print('retreat',r.move(bus,p['joints'],4,precision=True))
 s=r.state(bus);q=json.load(open('capabilities.json'))['parking_joints_deg'];heights=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)];print('park min',min(heights));assert min(heights)>.07
 print('park',r.move(bus,q,8,precision=True))
recording.stop_recording(success=True,notes='Cube2 extended handoff complete; arm parked for004 receive')