import robot_resources as r,recording,numpy as np,json
recording.start_recording('Retract from sidepush and park')
with r.hardware() as bus:
 for xyz in [[.115,-.295,.06],[.115,-.295,.13]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=0);print(r.move(bus,p['joints'],4,precision=True))
 s=r.state(bus);q=json.load(open('capabilities.json'))['parking_joints_deg'];heights=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)];assert min(heights)>.07
 print(r.move(bus,q,8,precision=True));print(r.move(bus,{'gripper':50},2))
recording.stop_recording(success=True,notes='Raised-face sidepush completed, arm parked and open')