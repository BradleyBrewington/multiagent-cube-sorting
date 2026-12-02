import robot_resources as r,recording
recording.start_recording('Cube2 guarded seam crossing sidepush')
with r.hardware() as bus:
 for y in [-.315,-.325]:
  s=r.state(bus);p=r.cartesian_plan([.115,y,.035],s['joints'],s['limits'],tilt=45,roll=0);o=r.move(bus,p['joints'],4,precision=True);print(o);assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<4
recording.stop_recording(success=False,notes='Sidepush at table-panel seam; inspect progress')