import robot_resources as r,recording
recording.start_recording('Guarded slow tabletop sidepush cube2 left for handoff')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':0},2))
 for xyz in [[.115,-.265,.10],[.115,-.265,.035]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=0);o=r.move(bus,p['joints'],5,precision=True);print(o);assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<4
recording.stop_recording(success=False,notes='Closed jaw positioned beside cube2 before guarded push')