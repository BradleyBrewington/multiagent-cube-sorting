import robot_resources as r,recording,json
print(recording.start_recording('Carry retained cube2 toward elevated left staging waypoint'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.22,-.21,.14],s['joints'],s['limits'],tilt=50,roll=0,offset=[0,-.025,0]);m=r.move(bus,p['joints'],6,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'tip':m['state']['tip_xyz_m'],'faults':m['state']['faults']}))
print(recording.stop_recording(bool(m['precision']['reached']),'Elevated transport segment reached; no release'))