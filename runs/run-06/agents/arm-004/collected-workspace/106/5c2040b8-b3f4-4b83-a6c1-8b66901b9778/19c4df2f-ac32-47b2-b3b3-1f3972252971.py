import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')

print(recording.start_recording('Receive cube2 for final ordered row: high approach'))
with r.hardware() as b:
 go(b,[.19,.25,.17],tilt=45,roll=30,sec=4)
 go(b,[.195,.311,.11],tilt=50,roll=30,sec=4)
 print('tip',r.state(b)['tip_xyz_m'])
print(recording.stop_recording(success=False,notes='High pregrasp only; inspect before descent'))
