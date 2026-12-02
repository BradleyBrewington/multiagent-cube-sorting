import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')

def pushgo(b,xyz,tilt=55,roll=0,sec=3):
 s=r.state(b);plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=[0,0,0])
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4:raise RuntimeError('Tracking deviation')

print(recording.start_recording('Position closed pusher in front of cube2'))
with r.hardware() as b:
 print(r.move(b,{'gripper':0},seconds=2))
 pushgo(b,[.255,.31,.10],tilt=60,sec=4)
 pushgo(b,[.255,.31,.025],tilt=60,sec=4)
print(recording.stop_recording(success=False,notes='Pusher outside front face; inspect before contact'))
