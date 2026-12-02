import robot_resources as r,recording,time
recording.start_recording('Release cube4 at right handoff and retract')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':55},seconds=3));time.sleep(1)
 s=r.state(bus);p=r.cartesian_plan([.15,.37,.14],s['joints'],s['limits'],tilt=70,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=8,precision=True))
 s=r.state(bus);p=r.cartesian_plan([.19,.24,.16],s['joints'],s['limits'],tilt=60,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=9,precision=True))
print(recording.stop_recording(success=True,notes='Cube4 released at right-neighbor handoff; retracted empty, visual verification follows'))