import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Increase cube3 clearance behind cube1')
 s=r.state(b);p=r.cartesian_plan([.14,.30,.06],s['joints'],s['limits'],tilt=45,roll=-15,offset=[.0221,.01175,0]);print(r.move(b,p['joints'],seconds=5,precision=True))
 recording.stop_recording(success=False,notes='Moved behindcube1 forclear placement')