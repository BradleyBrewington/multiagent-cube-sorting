import robot_resources as r,recording
recording.start_recording('Grasp cube1 after visual correction')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.268,.031,.030],s['joints'],s['limits'],tilt=30,roll=-15,offset=[0,-.027,0]);print(r.move(b,p['joints'],4,precision=True))
 print(r.grip(b))
recording.stop_recording(success=False,notes='Closure complete, pending lift')