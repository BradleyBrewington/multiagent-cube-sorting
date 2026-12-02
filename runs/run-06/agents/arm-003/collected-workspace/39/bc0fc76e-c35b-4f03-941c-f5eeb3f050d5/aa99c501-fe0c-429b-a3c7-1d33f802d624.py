import robot_resources as r, recording
with r.hardware() as bus:
 recording.start_recording('Move cube3 to right relay for left-to-right sorting')
 s=r.state(bus)
 p=r.cartesian_plan([.3035,.007,.12],s['joints'],s['limits'],tilt=30,roll=-45,offset=[.0221,.01175,0])
 print('plan',p['joints'],p['minimum_interpolated_tip_z_m'])
 print(r.move(bus,p['joints'],seconds=12,precision=True))
 recording.stop_recording(success=False,notes='Approach hover only; awaiting visual alignment, no grasp attempted.')