import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')
print(recording.start_recording('Cube1 low approach and effort-regulated grasp'))
with r.hardware() as b:
 go(b,[.180,.363,.035],tilt=50,sec=3)
 print('measured_tip',r.state(b)['tip_xyz_m'])
 print(r.grip(b))
print(recording.stop_recording(success=False,notes='Closure; retention not yet tested'))