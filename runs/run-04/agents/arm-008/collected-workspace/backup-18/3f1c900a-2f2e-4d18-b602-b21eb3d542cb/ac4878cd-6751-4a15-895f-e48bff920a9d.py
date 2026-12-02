import robot_resources as r,recording
recording.start_recording('Cube 2 visually corrected vertical pregrasp')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.279,-.010,.080],s['joints'],s['limits'],tilt=0,roll=40,offset=[0,-.032,0]);print(p['joints']);print(r.move(bus,p['joints'],4,precision=True))
print(recording.stop_recording(success=True,notes='Vertical pregrasp aligned outward from observed cube edge'))