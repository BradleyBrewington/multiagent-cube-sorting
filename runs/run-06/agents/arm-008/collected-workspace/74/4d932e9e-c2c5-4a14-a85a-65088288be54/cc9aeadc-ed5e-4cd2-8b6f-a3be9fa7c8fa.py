import robot_resources as r,recording
print(recording.start_recording('Cube2 observed tabletop slide second segment'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.32,-.155,.025],s['joints'],s['limits'],tilt=55,roll=0);print(r.move(b,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='Second 20mm backward/15mm left tabletop segment, fresh camera check next.'))