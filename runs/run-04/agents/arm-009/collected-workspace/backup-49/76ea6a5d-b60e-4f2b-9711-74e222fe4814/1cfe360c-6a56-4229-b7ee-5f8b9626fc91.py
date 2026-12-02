import robot_resources as r,recording,numpy as np,json
recording.start_recording('Retreat empty arm after corrected cube2 handoff')
with r.hardware() as bus:
 for xyz,tilt in [([.085,-.385,.10],55),([.14,-.30,.12],45)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=177.2,offset=[0,-.032,0]);print(r.move(bus,p['joints'],5,precision=True))
 s=r.state(bus);q=json.load(open('capabilities.json'))['parking_joints_deg'];heights=[r.tool_pose({j:s['joints'][j]+f*(q[j]-s['joints'][j]) for j in q})[2,3] for f in np.linspace(0,1,101)];assert min(heights)>.07
 print(r.move(bus,q,8,precision=True))
recording.stop_recording(success=True,notes='Empty arm parked after corrected handoff; verify cube camera')