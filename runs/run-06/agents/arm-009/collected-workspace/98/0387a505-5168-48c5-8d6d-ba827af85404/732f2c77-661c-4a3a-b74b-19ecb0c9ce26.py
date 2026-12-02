import robot_resources as r,recording
recording.start_recording('Place cube1 on seam handoff tabletop')
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.18,-.35,.055],s['joints'],s['limits'],tilt=50,roll=0,offset=[0,-.027,0]); print(r.move(b,p['joints'],7,precision=True))
recording.stop_recording(success=False,notes='Lowered for release; verifying surface clearance')