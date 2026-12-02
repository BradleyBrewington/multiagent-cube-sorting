import robot_resources as r,recording
recording.start_recording('Lower toward cube4 for visual alignment')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.214,-.257,.075],s['joints'],s['limits'],tilt=40,roll=39.43,offset=[-.005729,.024335,0]); print(r.move(bus,p['joints'],seconds=6,precision=True));print(r.state(bus)['tip_xyz_m'])
print(recording.stop_recording(success=True,notes='Intermediate approach; fresh camera before contact'))