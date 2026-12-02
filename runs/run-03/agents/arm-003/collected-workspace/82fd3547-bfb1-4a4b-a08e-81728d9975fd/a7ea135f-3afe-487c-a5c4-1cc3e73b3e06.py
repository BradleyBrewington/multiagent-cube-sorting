import robot_resources as r, recording
print(recording.start_recording(task='Move cube 4 rightward to arm-004 relay'))
with r.hardware() as bus:
 s=r.state(bus)
 p=r.cartesian_plan([.300,.005,.13],s['joints'],s['limits'],tilt=30,roll=-20,offset=[.024,.013,0])
 print('plan',p['joints'],p['minimum_interpolated_tip_z_m'])
 print(r.move(bus,p['joints'],seconds=4))
 print(r.state(bus))