import robot_resources as r,recording,numpy as np
recording.start_recording('Position closed fingertip outside cube2 forward face for slide')
with r.hardware() as b:
 s=r.state(b);xyz=list(s['tip_xyz_m']);xyz[2]=.13;p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=60,roll=0);print(r.move(b,p['joints'],6,precision=True))
 print(r.move(b,{'gripper':0},3))
 for xyz in [[.31,.31,.12],[.31,.31,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=60,roll=0);print(r.move(b,p['joints'],7,precision=True))
recording.stop_recording(success=False,notes='Positioned outside cube; slide pending visual contact')