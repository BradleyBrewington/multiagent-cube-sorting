import robot_resources as r, recording
recording.start_recording('Final bounded sidepush: align closed tip with cube 2 right side')
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.18,-.265,.06],s['joints'],s['limits'],tilt=45,roll=0)
 o=r.move(bus,p['joints'],4,precision=True)
 print(o)
 assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<3
recording.stop_recording(success=False,notes='Alignment only; final bounded push pending visual check')