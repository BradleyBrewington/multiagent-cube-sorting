import robot_resources as r,recording,json
print(recording.start_recording('Cube2 visually checked staging descent 25mm'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.18,-.31,.065],s['joints'],s['limits'],tilt=60,roll=0,offset=[0,-.025,0]);m=r.move(bus,p['joints'],4,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'tip':m['state']['tip_xyz_m'],'faults':m['state']['faults']}))
print(recording.stop_recording(bool(m['precision']['reached']),'Staging descent segment; release pending visual clearance'))