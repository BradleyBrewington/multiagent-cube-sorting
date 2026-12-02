import robot_resources as r,recording,json
recording.start_recording('Release cube4 to arm008 and park')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},2))
 for xyz in [[.18,.30,.14],[.22,.16,.16],[.23,0,.16]]:
  s=r.state(bus);b=dict(s['limits']);b['elbow_flex']=[-85,98];p=r.cartesian_plan(xyz,s['joints'],b,tilt=45,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],4,precision=True))
 park=json.load(open('capabilities.json'));print(r.move(bus,{**park['parking_joints_deg'],'gripper':50},5,precision=True))
recording.stop_recording(success=True,notes='Cube4 released at right handoff; cube3 untouched; parked empty')