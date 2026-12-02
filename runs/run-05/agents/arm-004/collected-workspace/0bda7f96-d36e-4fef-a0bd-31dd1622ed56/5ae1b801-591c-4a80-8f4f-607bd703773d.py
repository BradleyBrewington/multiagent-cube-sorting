import robot_resources as r, recording, numpy as np
print(recording.start_recording('Move cube 4 rightward after cubes 1,2,3'))
with r.hardware() as bus:
 s=r.state(bus)
 off=np.array(s['aperture_axis_tool'])*.024
 plan=r.cartesian_plan([.232,.085,.09],s['joints'],s['limits'],tilt=0,roll=0,offset=off)
 print('plan',plan)
 print(r.move(bus,plan['joints'],5,precision=True))
