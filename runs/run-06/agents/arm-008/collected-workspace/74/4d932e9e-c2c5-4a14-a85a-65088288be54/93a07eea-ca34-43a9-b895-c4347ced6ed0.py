import robot_resources as r,recording
print(recording.start_recording('Cube2 incremental descent for visual grasp alignment'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.282,-.020,.04],s['joints'],s['limits'],tilt=30,roll=-20,offset=[0,-.027,0]);print(r.move(b,p['joints'],4,precision=True));print(r.state(b))
print(recording.stop_recording(success=True,notes='Reached pregrasp only; awaiting current visual inspection.'))