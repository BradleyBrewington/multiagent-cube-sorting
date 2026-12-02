import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')

print(recording.start_recording('Place final cube2 and reveal ordered row'))
with r.hardware() as b:
 print(r.move(b,{'gripper':45},seconds=2))
 go(b,[.24,-.05,.075],tilt=0,roll=15,sec=3)
 go(b,[.24,-.05,.14],tilt=25,roll=15,sec=4)
print(recording.stop_recording(success=True,notes='Cube2 released between1 and3; verify final four-number order'))
