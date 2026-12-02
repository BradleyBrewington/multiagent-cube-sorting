import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')
print(recording.start_recording('Cube3 final jaw spacing and orientation'))
with r.hardware() as b:
 go(b,[.180,-.175,.12],tilt=20,roll=40,sec=3)
 print(r.move(b,{'gripper':40},seconds=1))
 go(b,[.180,-.175,.12],tilt=20,roll=55,sec=2)
 go(b,[.180,-.175,.05],tilt=10,roll=55,sec=3)
 print('tip',r.state(b)['tip_xyz_m'])
print(recording.stop_recording(success=False,notes='Reduced jaw clearance near cube1'))