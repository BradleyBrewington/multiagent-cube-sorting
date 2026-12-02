import robot_resources as r,recording,numpy as np,json
recording.start_recording('Park empty arm008 after cube2 handoff')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.17,-.21,.14],s['joints'],s['limits'],tilt=40,roll=72.4,offset=[0,-.032,0]);print(r.move(bus,p['joints'],5,precision=True))
 s=r.state(bus);target=json.load(open('capabilities.json'))['parking_joints_deg'];pts=[r.tool_pose({j:s['joints'][j]+f*(target[j]-s['joints'][j]) for j in target})[:3,3] for f in np.linspace(0,1,100)];print('minimum park path tip height',min(p[2] for p in pts))
 if min(p[2] for p in pts)<.09: raise RuntimeError('Parking interpolation too low')
 print(r.move(bus,target,8,precision=True));print(r.move(bus,{'gripper':50},1,precision=True));print(r.state(bus)['joints'])
print(recording.stop_recording(success=True,notes='Empty arm parked after observed cube2 placement'))