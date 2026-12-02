import robot_resources as r,recording
recording.start_recording('Cube2 final guarded15mm seam sidepush')
with r.hardware() as bus:
 for y in [-.315,-.32,-.325]:
  s=r.state(bus);p=r.cartesian_plan([.115,y,.06],s['joints'],s['limits'],tilt=45,roll=0);o=r.move(bus,p['joints'],3,precision=True);print(o);assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<3
recording.stop_recording(success=False,notes='Guarded push complete; verify cube before retreat')