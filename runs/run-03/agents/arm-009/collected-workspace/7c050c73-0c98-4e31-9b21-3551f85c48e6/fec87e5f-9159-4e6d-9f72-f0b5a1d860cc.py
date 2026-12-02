import robot_resources as r,recording,json
recording.start_recording('Retreat empty arm009 and park')
with r.hardware() as bus:
 for xyz,tilt in [([.17,-.30,.16],50),([.23,-.15,.16],40),([.23,0,.16],30)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],4,precision=True))
 park=json.load(open('capabilities.json'));print(r.move(bus,{**park['parking_joints_deg'],'gripper':50},5,precision=True))
recording.stop_recording(success=True,notes='Cube1 relay left complete; arm parked empty')