import robot_resources as r,recording
recording.start_recording('Closed jaw outside front of cube2')
with r.hardware() as b:
 for xyz in [[.30,.31,.12],[.30,.31,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=70,roll=0);print(r.move(b,p['joints'],7,precision=True))
recording.stop_recording(success=False,notes='Outside frontal contact position')