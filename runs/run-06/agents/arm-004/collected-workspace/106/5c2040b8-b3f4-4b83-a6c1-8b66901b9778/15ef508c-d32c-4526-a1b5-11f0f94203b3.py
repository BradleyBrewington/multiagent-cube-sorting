import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>3: raise RuntimeError('Tracking deviation')
print(recording.start_recording('Receive cube1 from shared seam: high approach'))
with r.hardware() as b:
 print(r.move(b,{'shoulder_pan':-65,'wrist_roll':0},seconds=4,precision=True))
 go(b,[.180,.363,.11],tilt=55,sec=5)
print(recording.stop_recording(success=False,notes='High approach only; sorting in progress'))