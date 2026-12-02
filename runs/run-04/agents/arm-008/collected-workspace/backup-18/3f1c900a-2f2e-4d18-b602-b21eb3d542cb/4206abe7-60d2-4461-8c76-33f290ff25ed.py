import robot_resources as r,recording
recording.start_recording('Cube 2 descent to side contact height')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.270,-.0244,.030],s['joints'],s['limits'],tilt=10,roll=28,offset=[0,-.024,0]);print(r.move(bus,p['joints'],4,precision=True));print(r.state(bus)['tip_xyz_m'])
print(recording.stop_recording(success=True,notes='Descent segment complete; visually checking contact alignment before closure'))