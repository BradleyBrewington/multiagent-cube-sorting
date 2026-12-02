import robot_resources as r,recording,numpy as np
recording.start_recording('Cube4 test lift')
with r.hardware() as bus:
 s=r.state(bus);off=np.array(s['aperture_axis_tool'])*.024
 p=r.cartesian_plan([.232,.085,.08],s['joints'],s['limits'],tilt=0,roll=0,offset=off)
 print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Test lift awaiting visual retention confirmation')