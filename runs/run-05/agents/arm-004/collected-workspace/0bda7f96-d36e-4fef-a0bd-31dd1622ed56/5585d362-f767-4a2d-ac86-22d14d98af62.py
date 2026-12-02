import robot_resources as r,recording,numpy as np
recording.start_recording('Cube4 rightward transfer')
with r.hardware() as bus:
 s=r.state(bus);off=np.array(s['aperture_axis_tool'])*.024
 p=r.cartesian_plan([.232,.165,.08],s['joints'],s['limits'],tilt=10,roll=0,offset=off)
 print(r.move(bus,p['joints'],5,precision=True))
 s=r.state(bus)
 p=r.cartesian_plan([.232,.165,.038],s['joints'],s['limits'],tilt=0,roll=0,offset=off)
 print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=False,notes='Transferred and lowered; release pending visual inspection')