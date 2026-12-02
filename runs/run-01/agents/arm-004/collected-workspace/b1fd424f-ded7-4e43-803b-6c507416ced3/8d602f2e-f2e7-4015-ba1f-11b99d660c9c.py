import robot_resources as r,recording,json
recording.start_recording('Cube4 final2degree shoulder-only supported-placement step')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_lift':25.5},3,precision=False)
 print(json.dumps({'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Placement visual check before opening')