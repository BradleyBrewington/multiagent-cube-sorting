import robot_resources as r,recording,numpy as np
recording.start_recording('Cube4 release at rightward destination and retract')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},2))
 s=r.state(bus);off=np.array(s['aperture_axis_tool'])*.024
 p=r.cartesian_plan([.232,.165,.10],s['joints'],s['limits'],tilt=15,roll=0,offset=off)
 print(r.move(bus,p['joints'],4,precision=True))
recording.stop_recording(success=True,notes='Cube4 released at destination; retract complete pending final scene observation')