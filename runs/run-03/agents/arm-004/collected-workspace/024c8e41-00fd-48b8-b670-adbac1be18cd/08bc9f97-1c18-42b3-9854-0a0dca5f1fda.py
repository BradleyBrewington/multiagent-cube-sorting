import robot_resources as r,recording
recording.start_recording('Visually adjusted descent beside cube4')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.204,-.264,.045],s['joints'],s['limits'],tilt=40,roll=39.43,offset=[-.005729,.024335,0]); print(r.move(bus,p['joints'],seconds=5,precision=True));print(r.state(bus)['tip_xyz_m'])
print(recording.stop_recording(success=True,notes='Lowered open jaws for contact alignment; not yet grasped'))