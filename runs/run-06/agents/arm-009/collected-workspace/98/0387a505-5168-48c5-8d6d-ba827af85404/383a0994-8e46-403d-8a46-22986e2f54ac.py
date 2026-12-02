import robot_resources as r,recording,numpy as np
recording.start_recording('Carry cube1 to left seam handoff')
with r.hardware() as b:
 s=r.state(b);T=np.array(s['tip_transform']);xyz=T[:3,3]+T[:3,:3]@np.array([0,-.027,0]);xyz[2]=.135
 p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=32,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],6,precision=True))
 s=r.state(b);p=r.cartesian_plan([.18,-.35,.12],s['joints'],s['limits'],tilt=60,roll=0,offset=[0,-.027,0]);print(r.move(b,p['joints'],12,precision=True))
recording.stop_recording(success=False,notes='Carried to seam; pending placement')