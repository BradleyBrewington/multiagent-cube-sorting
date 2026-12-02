import robot_resources as r,json,recording
print(recording.start_recording('Cube2 grasp and10mm retention test'))
with r.hardware() as bus:
 g=r.grip(bus);print('GRIP',json.dumps(g))
 if g['contact_hold'] is not None and not any(g['state']['faults'].values()):
  s=r.state(bus); p=r.cartesian_plan([.2654,-.0126,.040],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0]);m=r.move(bus,p['joints'],2,precision=True);print('LIFT',json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Retention verdict pending current images; no success claim yet')