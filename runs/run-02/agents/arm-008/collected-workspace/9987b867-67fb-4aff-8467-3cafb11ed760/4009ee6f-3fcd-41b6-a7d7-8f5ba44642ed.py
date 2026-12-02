import robot_resources as r,json,recording
print(recording.start_recording('Cube2 second grasp for improved left handoff and10mm test lift'))
with r.hardware() as bus:
 g=r.grip(bus);print('grip',json.dumps({'hold':g['contact_hold'],'feedback':g['feedback'],'joints':g['state']['joints'],'tip':g['state']['tip_xyz_m'],'faults':g['state']['faults']}))
 if g['contact_hold'] is not None and not any(g['state']['faults'].values()):
  s=r.state(bus);p=r.cartesian_plan([.246,-.182,.043],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0]);m=r.move(bus,p['joints'],2.5,precision=True);print('lift',json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Retention verdict pending images')