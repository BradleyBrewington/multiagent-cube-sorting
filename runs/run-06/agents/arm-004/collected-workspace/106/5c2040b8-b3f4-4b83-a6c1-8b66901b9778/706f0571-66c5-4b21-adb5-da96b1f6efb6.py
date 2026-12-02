import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')
print(recording.start_recording('Cube1 reapproach after failed retention'))
with r.hardware() as b:
 print(r.move(b,{'gripper':50},seconds=1))
 go(b,[.20,.375,.10],tilt=60,roll=30,sec=4)
 print('measured_tip',r.state(b)['tip_xyz_m'])
print(recording.stop_recording(success=False,notes='Empty realignment above cube'))