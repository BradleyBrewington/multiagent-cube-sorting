import robot_resources as r,recording
print(recording.start_recording('Cube 2 guarded descent to pregrasp'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.270,-.0244,.060],s['joints'],s['limits'],tilt=10,roll=28,offset=[0,-.024,0]);print(r.move(bus,p['joints'],4,precision=True));print(r.state(bus)['tip_xyz_m'])
print(recording.stop_recording(success=True,notes='Pregrasp descent segment complete; no closure yet'))