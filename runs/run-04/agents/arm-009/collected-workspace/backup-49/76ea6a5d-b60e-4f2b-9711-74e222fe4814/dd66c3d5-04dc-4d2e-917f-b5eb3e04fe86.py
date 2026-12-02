import robot_resources as r,recording
recording.start_recording('Cube2 first guarded20mm sidepush')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.115,-.285,.035],s['joints'],s['limits'],tilt=45,roll=0);o=r.move(bus,p['joints'],4,precision=True);print(o);assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<4
recording.stop_recording(success=False,notes='First slow sidepush; verify cube displacement')