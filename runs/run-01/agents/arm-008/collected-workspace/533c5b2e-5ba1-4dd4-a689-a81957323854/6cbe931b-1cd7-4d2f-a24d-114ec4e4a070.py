import robot_resources as r,recording,json
print(recording.start_recording('Reduce extension and change posture after precision-bound arrival'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.18,-.31,.09],s['joints'],s['limits'],tilt=60,roll=0,offset=[0,-.025,0]);m=r.move(bus,p['joints'],6,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'tip':m['state']['tip_xyz_m'],'faults':m['state']['faults']}))
print(recording.stop_recording(bool(m['precision']['reached']),'Changed posture/retracted 10mm radial components, not retry of extended target'))