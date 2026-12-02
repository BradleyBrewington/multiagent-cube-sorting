import robot_resources as r,recording
recording.start_recording('Cube2 short vertical retention-check lift')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.279,-.010,.060],s['joints'],s['limits'],tilt=0,roll=40,offset=[0,-.032,0]);print(r.move(bus,p['joints'],4,precision=True));print(r.state(bus)['joints'])
print(recording.stop_recording(success=True,notes='Short lift complete; camera retention check follows'))