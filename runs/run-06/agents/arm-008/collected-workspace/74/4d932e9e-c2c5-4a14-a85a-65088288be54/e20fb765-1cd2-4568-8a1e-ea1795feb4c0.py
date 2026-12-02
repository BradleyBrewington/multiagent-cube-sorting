import robot_resources as r,recording
print(recording.start_recording('Cube2 short backward tabletop slide'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.26,-.195,.025],s['joints'],s['limits'],tilt=55,roll=0);print(r.move(b,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='20mm backward segment; inspect contact and cube.'))