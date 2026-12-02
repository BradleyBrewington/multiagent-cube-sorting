import robot_resources as r, robot_geometry as g, json, numpy as np, recording
p=json.load(open('robot_geometry.json'))
o=g.parallel_contact_offset(p,.055)['offset_tool_m']
def go(b,xyz,tilt=50,roll=0,sec=3):
 s=r.state(b); plan=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=o)
 out=r.move(b,plan['joints'],seconds=sec,precision=True);print(out)
 if max(abs(out['final'][j]-v) for j,v in out['requested'].items())>4: raise RuntimeError('Tracking deviation')

print(recording.start_recording('Park after verified sorting completion'))
with r.hardware() as b:
 q=r.state(b)['joints'];dest=json.load(open('capabilities.json'))['parking_joints_deg']
 zs=[r.tool_pose({j:q[j]+f*(dest[j]-q[j]) for j in dest})[2,3] for f in np.linspace(0,1,41)]
 print('min_z',min(zs));assert min(zs)>.1
 print(r.move(b,dict(dest,gripper=50),seconds=5,precision=True))
 print('faults',r.state(b)['faults'])
print(recording.stop_recording(success=True,notes='Sorted1,2,3,4 left-to-right, arm parked clear'))
