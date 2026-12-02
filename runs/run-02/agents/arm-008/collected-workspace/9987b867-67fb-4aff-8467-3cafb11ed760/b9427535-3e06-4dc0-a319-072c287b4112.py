import robot_resources as r,json,recording
recording.start_recording('Cube2 bounded left push: empty close and elevated right-side approach')
with r.hardware() as bus:
 m=r.move(bus,{'gripper':0},2,precision=True)
 s=r.state(bus); p=r.cartesian_plan([.24,-.155,.10],s['joints'],s['limits'],tilt=40,roll=0)
 m=r.move(bus,p['joints'],4,precision=True)
 print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Approach substep only; no object contact or push yet.')