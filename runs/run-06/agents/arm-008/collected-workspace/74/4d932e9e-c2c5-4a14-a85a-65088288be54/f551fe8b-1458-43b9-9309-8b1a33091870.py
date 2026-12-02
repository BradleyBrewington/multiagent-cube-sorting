import robot_resources as r,recording
print(recording.start_recording('Cube2 tabletop slide first short segment'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.34,-.14,.025],s['joints'],s['limits'],tilt=55,roll=0);print(r.move(b,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='20mm backward,10mm left closed-tip slide; inspect object motion.'))