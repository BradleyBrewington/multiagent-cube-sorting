import robot_resources as r,json,recording
recording.start_recording('Retract empty tool toward central clear workspace')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.24,-.15,.10],s['joints'],s['limits'],tilt=40,roll=0)
 m=r.move(bus,p['joints'],4,precision=True)
 print(json.dumps({'precision':m['precision'],'faults':m['state']['faults'],'tip':m['state']['tip_xyz_m']}))
recording.stop_recording(False,'Empty retraction, no grasp attempt.')