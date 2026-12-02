import robot_resources as r,recording
recording.start_recording('Final bounded visually aligned sidepush setup')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':0},2))
 for xyz in [[.16,-.265,.10],[.16,-.265,.06]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=0);o=r.move(bus,p['joints'],5,precision=True);print(o);assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<3
recording.stop_recording(success=False,notes='Final push setup; visual contact alignment before advancing')