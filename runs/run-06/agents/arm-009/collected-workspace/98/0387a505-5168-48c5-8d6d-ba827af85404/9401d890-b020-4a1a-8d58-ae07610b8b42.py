import robot_resources as r,recording
recording.start_recording('Move pusher above and outside cube2 right side')
with r.hardware() as b:
 for xyz in [[.22,.335,.11],[.20,.39,.10],[.20,.39,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=70,roll=0);print(r.move(b,p['joints'],6,precision=True))
recording.stop_recording(success=False,notes='Outside right-side position, pending visual')