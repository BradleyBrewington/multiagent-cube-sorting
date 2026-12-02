import robot_resources as r,numpy as np,recording
print(recording.start_recording('Cube1 effort regulated grasp and12mm retention test'))
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g)
 if not any(g['state']['faults'].values()) and g['feedback'].get('outcome')!='fault':
  s=r.state(bus);p=r.cartesian_plan([.306,.003,.042],s['joints'],s['limits'],tilt=30,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
  m=r.move(bus,p['joints'],3,precision=True);print('lift',m['precision'],m['state']['joints'],m['state']['tip_xyz_m'])
recording.stop_recording(False,'Grasp retention pending current camera verification; not yet a verified grasp success.')