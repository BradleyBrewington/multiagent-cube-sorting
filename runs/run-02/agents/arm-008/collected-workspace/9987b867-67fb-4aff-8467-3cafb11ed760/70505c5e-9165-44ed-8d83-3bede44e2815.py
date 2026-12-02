import robot_resources as r,json,recording
recording.start_recording('Cube2 bounded left push approach15mm')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.24,-.170,.028],s['joints'],s['limits'],tilt=40,roll=0)
 m=r.move(bus,p['joints'],3,precision=True)
 print(json.dumps({'precision':m['precision'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Small contact-approach segment; push outcome pending.')