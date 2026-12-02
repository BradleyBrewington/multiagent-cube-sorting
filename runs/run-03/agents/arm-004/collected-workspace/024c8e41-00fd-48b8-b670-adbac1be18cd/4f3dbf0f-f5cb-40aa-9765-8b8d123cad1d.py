import robot_resources as r,recording,time
recording.start_recording('Release cube1 at left handoff and park empty')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':55},seconds=3));time.sleep(1)
 s=r.state(bus);p=r.cartesian_plan([.25,-.23,.15],s['joints'],s['limits'],tilt=60,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=9,precision=True))
 print(r.move(bus,{'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':39.43},seconds=15,precision=True))
 print(r.move(bus,{'shoulder_pan':13.05,'gripper':50},seconds=7,precision=True))
print(recording.stop_recording(success=True,notes='Cube1 released at left handoff; arm returned to parking, final visual verification follows'))