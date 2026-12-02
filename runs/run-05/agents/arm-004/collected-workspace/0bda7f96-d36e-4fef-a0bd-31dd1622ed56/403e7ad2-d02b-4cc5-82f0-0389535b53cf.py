import robot_resources as r, recording,numpy as np
recording.start_recording('Cube4 descend and grasp')
with r.hardware() as bus:
 s=r.state(bus);off=np.array(s['aperture_axis_tool'])*.024
 plan=r.cartesian_plan([.232,.085,.035],s['joints'],s['limits'],tilt=0,roll=0,offset=off)
 print(r.move(bus,plan['joints'],3,precision=True))
 print('grip',r.grip(bus))
recording.stop_recording(success=False,notes='Grasp closure; retention not yet inspected')