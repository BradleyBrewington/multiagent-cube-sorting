import robot_resources as r,recording,json
recording.start_recording('Cube4 small shoulder-only setdown adjustment accounting for observed static lag')
with r.hardware() as bus:
 s=r.state(bus)
 print('before',json.dumps({'q':s['joints'],'goals':s['goals']}))
 o=r.move(bus,{'shoulder_lift':14},3,precision=False)
 print(json.dumps({'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Recovery setdown adjustment; visual check before release')