import robot_resources as r, recording
recording.start_recording('Final bounded gentle left sidepush of cube 2: last 5mm and withdrawal')
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.18,-.34,.06],s['joints'],s['limits'],tilt=45,roll=0)
 o=r.move(bus,p['joints'],4,precision=True)
 print(o)
 assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<3, 'Stop on tracking resistance'
 s=r.state(bus)
 p=r.cartesian_plan([.18,-.275,.06],s['joints'],s['limits'],tilt=45,roll=0)
 o=r.move(bus,p['joints'],6,precision=True)
 print('Withdraw',o)
 assert max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])<3
recording.stop_recording(success=False,notes='Final bounded push ended; inspect actual resulting handoff position')