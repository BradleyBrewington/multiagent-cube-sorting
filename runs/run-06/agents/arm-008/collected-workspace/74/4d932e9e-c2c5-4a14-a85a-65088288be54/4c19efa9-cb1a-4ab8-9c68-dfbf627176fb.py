import robot_resources as r,recording
print(recording.start_recording('Cube2 final side grasp alignment'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.290,-.020,.025],s['joints'],s['limits'],tilt=30,roll=-20,offset=[0,-.027,0]);print(r.move(b,p['joints'],3,precision=True))
print(recording.stop_recording(success=True,notes='Reached low pregrasp; no closure yet.'))