import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')
print(recording.start_recording('Cube3 clear lift and jaw-side correction'))
with r.hardware() as b:
 go(b,[.250,-.336,.13],tilt=60,roll=20,sec=3)
 go(b,[.230,-.350,.13],tilt=60,roll=20,sec=3)
 go(b,[.230,-.350,.055],tilt=60,roll=20,sec=3)
 print('tip',r.state(b)['tip_xyz_m'])
print(recording.stop_recording(success=False,notes='Second alignment clear of fixed edge'))