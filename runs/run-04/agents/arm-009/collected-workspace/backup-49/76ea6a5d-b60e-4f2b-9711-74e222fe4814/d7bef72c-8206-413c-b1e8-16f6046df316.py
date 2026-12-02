import robot_resources as r,recording,numpy as np,json
recording.start_recording('Cube2 final corrected placement and parking')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.10,-.385,.028],s['joints'],s['limits'],tilt=50,roll=170,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True));print(r.move(bus,{'gripper':50},2))
 for xyz in [[.10,-.385,.08],[.14,-.30,.12]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=50,roll=170,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True))
 s=r.state(bus);q=json.load(open('capabilities.json'))['parking_joints_deg'];heights=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)];assert min(heights)>.07
 print(r.move(bus,q,8,precision=True))
recording.stop_recording(success=True,notes='Further-left cube2 handoff complete; arm parked')