import robot_resources as r,recording
recording.start_recording('Complete cube2 low approach and partial closure')
with r.hardware() as b:
 s=r.state(b);print(s['tip_xyz_m'])
 p=r.cartesian_plan([.256,.238,.035],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],4,precision=True))
 print(r.move(b,{'gripper':35},2))
recording.stop_recording(success=False,notes='Partial closure pending view')