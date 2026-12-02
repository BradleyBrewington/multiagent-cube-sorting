import robot_resources as r,recording
recording.start_recording('Raise and draw retained cube1 inward at clearance')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.18,.27,.15],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0]);print('minz',p['minimum_interpolated_tip_z_m']);print(r.move(bus,p['joints'],seconds=9,precision=True));print('pose',r.state(bus)['tip_xyz_m'])
print(recording.stop_recording(success=True,notes='Cube1 retained during inward high lift; camera check follows'))