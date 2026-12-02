import robot_resources as r,recording
print(recording.start_recording('Cube2 short low carry toward receiver with unchanged wrist orientation'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.29,-.21,.075],s['joints'],s['limits'],tilt=40,roll=-75,offset=[0,-.03,0]);print(r.move(b,p['joints'],5,precision=True))
print(recording.stop_recording(success=False,notes='Short incremental transfer; camera must confirm object followed.'))