import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')
print(recording.start_recording('Cube3 regulated grasp'))
with r.hardware() as b:
 go(b,[.276,-.263,.035],tilt=45,roll=10,sec=3)
 out=r.grip(b);print(out['feedback'],out['state']['joints']['gripper'])
print(recording.stop_recording(success=False,notes='Cube3 closure pending retention test'))