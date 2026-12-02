import robot_resources as r,recording,json
recording.start_recording('Release cube1 on relay and park')
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 s=r.state(b);p=r.cartesian_plan([.18,-.35,.12],s['joints'],s['limits'],tilt=60,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],6,precision=True))
 home=json.load(open('capabilities.json'))['parking_joints_deg'];print(r.move(b,home,16,precision=True))
recording.stop_recording(success=True,notes='Cube1 released at seam; parked for arm004 receipt')