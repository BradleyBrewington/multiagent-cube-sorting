import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')

print(recording.start_recording('Release slipped cube2 safely before slide recovery'))
with r.hardware() as b:
 go(b,[.195,.311,.035],tilt=40,roll=75,sec=3)
 print(r.move(b,{'gripper':50},seconds=2,precision=True))
 go(b,[.19,.30,.12],tilt=50,roll=30,sec=4)
print(recording.stop_recording(success=False,notes='Cube released back on table; prepare controlled slide'))
