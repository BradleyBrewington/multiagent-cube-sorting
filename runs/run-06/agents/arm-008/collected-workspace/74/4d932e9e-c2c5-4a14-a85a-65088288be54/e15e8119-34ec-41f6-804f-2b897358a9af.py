import robot_resources as r,recording
print(recording.start_recording('Cube2 short tabletop slide continuation'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.28,-.195,.025],s['joints'],s['limits'],tilt=55,roll=0);print(r.move(b,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='Short slide segment; no final handoff claimed.'))