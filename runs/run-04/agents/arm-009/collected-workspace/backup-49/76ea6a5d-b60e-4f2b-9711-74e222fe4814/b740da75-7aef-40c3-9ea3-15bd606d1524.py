import robot_resources as r,recording
recording.start_recording('Retract from blocked low sidepush and raise clearance')
with r.hardware() as bus:
 for xyz in [[.115,-.28,.045],[.115,-.28,.060]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=45,roll=0);o=r.move(bus,p['joints'],4,precision=True);print(o);assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<4
recording.stop_recording(success=False,notes='Raised contact after low seam obstruction, no forcing')