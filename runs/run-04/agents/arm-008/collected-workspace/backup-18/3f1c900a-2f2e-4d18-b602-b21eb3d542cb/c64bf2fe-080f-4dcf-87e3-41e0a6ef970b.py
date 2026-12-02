import robot_resources as r,recording
recording.start_recording('Retract after visual cube displacement during descent')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.270,-.0244,.085],s['joints'],s['limits'],tilt=10,roll=28,offset=[0,-.024,0]);print(r.move(bus,p['joints'],4,precision=True))
print(recording.stop_recording(success=True,notes='Retracted open gripper; cube remains on table; will re-align with observed position'))