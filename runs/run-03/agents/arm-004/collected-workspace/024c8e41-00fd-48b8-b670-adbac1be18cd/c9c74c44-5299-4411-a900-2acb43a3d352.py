import robot_resources as r,recording
recording.start_recording('Approach cube4 at high clearance')
with r.hardware() as bus:
 s=r.state(bus); p=r.cartesian_plan([.214,-.257,.13],s['joints'],s['limits'],tilt=50,roll=39.43,offset=[-.005729,.024335,0])
 print('plan',p['joints'],p['minimum_interpolated_tip_z_m'])
 print(r.move(bus,p['joints'],seconds=13,precision=True))
 print('pose',r.state(bus)['tip_xyz_m'])
print(recording.stop_recording(success=True,notes='High approach reached; grasp not attempted yet'))