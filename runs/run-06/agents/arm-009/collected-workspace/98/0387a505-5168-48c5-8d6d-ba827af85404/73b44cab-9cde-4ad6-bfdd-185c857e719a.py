import robot_resources as r,recording
recording.start_recording('Retained cube2 approach seam in short tilt transition')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.15,-.29,.12],s['joints'],s['limits'],tilt=50,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],10,precision=True))
recording.stop_recording(success=False,notes='Inspect retention before final seam approach')