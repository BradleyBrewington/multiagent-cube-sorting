import robot_resources as r,recording,json
recording.start_recording('Clear cube2 and adjacent parked arm; return to parking')
with r.hardware() as b:
 for xyz in [[.20,.30,.075],[.20,.23,.14]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=60,roll=0);print(r.move(b,p['joints'],7,precision=True))
 print(r.move(b,json.load(open('capabilities.json'))['parking_joints_deg'],16,precision=True));print(r.move(b,{'gripper':50},2))
recording.stop_recording(success=True,notes='Cleared adjacent arm and parked for arm008 recovery')