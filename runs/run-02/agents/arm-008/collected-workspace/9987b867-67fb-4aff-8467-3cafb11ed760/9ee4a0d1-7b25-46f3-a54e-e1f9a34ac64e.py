import robot_resources as r,json,recording
recording.start_recording('Empty elevated return from improved handoff')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.255,-.08,.14],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0]);m=r.move(bus,p['joints'],5,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults']}))
recording.stop_recording(False,'Empty reset only')